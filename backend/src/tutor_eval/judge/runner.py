"""Orkestratörsüz hakem çalıştırma: her grup için ayrı bir `claude -p` süreci.

Orkestratör oturumu (Opus) kalibrasyonda kotanın yarısından fazlasını kendi bağlamını yeniden
okumaya harcadı. Bu modül aynı döngüyü (eval/judge/ORKESTRATOR.md, "Bir grubun döngüsü") kodla
yürütür: `pending` → grup başına temiz bağlamlı bir `claude -p --model <hakem>` (prompt, subagent
prompt'unun aynısı; yalnızca Read ve Write araçları) → `log_batch` → sonda `validate`. Hakem tarafı
değişmez: aynı model, aynı madde dosyası, aynı talimat, her grup temiz bağlam.

Farklar: süreç proje klasörünün dışında çalışır (projenin CLAUDE.md'si yüklenmez), MCP sunucuları
ve skill'ler yüklenmez. Geçersiz cevaplar için karar (düzeltme ya da `retire`) yine elle verilir.

Her grubun CLI çıktısının özeti (maliyet karşılığı, tur, token, hata) `<görev>/cli_runs.jsonl`
dosyasına yazılır; kota ölçümü buradan yapılır.
"""

import json
import re
import shlex
import subprocess
import tempfile
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from .store import MODEL_IDS, log_batch, pending, validate

PROMPT = (
    "Sen bir değerlendirme hakemisin. Aşağıdaki her madde için: madde dosyasını Read ile oku, "
    'içindeki talimatı uygula ve cevabını yalnızca dosyadaki "Cevap biçimi"ne uyan tek bir JSON '
    "nesnesi olarak, verilen cevap yoluna Write ile yaz (kod çiti ya da açıklama ekleme). Yalnızca "
    "Read ve Write araçlarını kullan: Bash, arama ya da başka hiçbir araç (MCP araçları dahil) "
    "kullanma; başka hiçbir dosyayı okuma ya da yazma. Kanıt alıntılarını madde dosyasındaki "
    "metinden birebir kopyala. Maddeleri birbirinden bağımsız değerlendir. Bitince yalnızca "
    "yazdığın dosyaların yollarını listele."
)
GROUP_N = {
    "judge_faithfulness": 4,
    "judge_faithfulness_verify": 4,
    "judge_segment_checklist": 5,
    "judge_lesson_checklist": 3,
    "judge_storyboard_checklist": 3,
    "judge_pairwise_segment": 5,
    "judge_pairwise_storyboard": 3,
    "judge_tone": 10,
    "solver": 4,
}
# Düşünme seviyesi (`--effort`; karar, 6 Aralık; kota): Sonnet'te maliyetin çoğu düşünme
# token'ı. Tam çalıştırmada Sonnet `low`; Haiku varsayılanda kalır (kalibrasyondaki ayar).
# Sonnet'in kalibrasyon cevapları varsayılan seviyeyle yazılmıştı (sınırlılık).
EFFORT = {"sonnet": "low"}
# Claude Code'un 4 Aralık'taki kota mesajı: "You've hit your session limit · resets 9:50pm"
LIMIT = re.compile(
    r"session limit|usage limit|weekly limit|rate limit|limit reached|hit your .{0,20}limit"
    r"|resets \d|quota|429|overloaded",
    re.I,
)
TIMEOUT = 15 * 60


def prompt_for(group: list[dict]) -> str:
    lines = [PROMPT, ""]
    lines += [f"{n}. madde: `{x['item']}` → cevap: `{x['answer']}`" for n, x in enumerate(group, 1)]
    return "\n".join(lines)


def command(
    claude: list[str], judge: str, prompt: str, root: Path, effort: str | None = None
) -> list[str]:
    extra = ["--effort", effort] if effort else []
    return [
        *claude,
        "-p",
        prompt,
        "--model",
        MODEL_IDS[judge],  # kısaltma ("haiku") eski bir modele gidebiliyor; tam kimlik
        "--tools",
        "Read,Write",
        "--allowedTools",
        "Read,Write",
        "--permission-mode",
        "acceptEdits",
        "--add-dir",
        str(root),
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--output-format",
        "json",
        *extra,
    ]


def _item_id(entry: dict) -> str:
    return Path(entry["answer"]).stem


def _say(message: str) -> None:
    print(message, flush=True)  # tee/dosyaya anında düşsün


def _summary(proc: subprocess.CompletedProcess | None, error: str = "") -> dict:
    """CLI'nin JSON çıktısından kota ölçümü için gereken alanlar."""
    if proc is None:
        return {"is_error": True, "error": error}
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {
            "is_error": True,
            "returncode": proc.returncode,
            "error": (proc.stderr or proc.stdout)[-500:],
        }
    usage = out.get("usage") or {}
    return {
        "is_error": bool(out.get("is_error")) or proc.returncode != 0,
        "returncode": proc.returncode,
        "cost_usd": out.get("total_cost_usd"),
        "turns": out.get("num_turns"),
        "duration_s": round((out.get("duration_ms") or 0) / 1000, 1),
        "models": sorted((out.get("modelUsage") or {}).keys()),
        "model_usage": out.get("modelUsage") or {},
        "usage": {
            k: usage.get(k)
            for k in (
                "input_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
                "output_tokens",
            )
        },
        "error": str(out.get("result", ""))[-500:] if out.get("is_error") else "",
        "result_tail": str(out.get("result", ""))[-300:],
    }


def run(
    root: Path,
    task: str,
    judge: str,
    subset: str = "all",
    n: int | None = None,
    parallel: int = 4,
    max_groups: int | None = None,
    claude: list[str] | None = None,
    dry_run: bool = False,
    say: Callable[[str], None] = _say,
    effort: str | None = "",
) -> dict:
    """Bekleyen maddeleri gruplar hâlinde puanlatır. Kota mesajı, yanlış model ya da art arda 3
    hatalı grup görülünce yeni grup başlatmaz ve sürmekte olan süreçleri sonlandırır (limitte asılı
    kalmasınlar; yazılmış cevaplar kalır, yazılmayanlar sonraki çalıştırmada yeniden verilir).
    Döner: özet (grup, yazılan cevap, maliyet, doğrulama, `stopped`)."""
    claude = claude or ["claude"]
    n = n or GROUP_N[task]
    if effort == "":  # verilmediyse hakemin tablodaki seviyesi; None: CLI varsayılanı
        effort = EFFORT.get(judge)
    repeat = subset == "repeat"
    log_judge = f"{judge}_r2" if repeat else judge
    todo = pending(root, task, judge, subset, 10**9)
    groups = [todo[i : i + n] for i in range(0, len(todo), n)]
    if max_groups is not None:
        groups = groups[:max_groups]
    if dry_run:
        for g in groups[:2]:
            say(shlex.join(command(claude, judge, prompt_for(g), root, effort)))
        return {
            "groups": len(groups),
            "items": sum(map(len, groups)),
            "effort": effort or "varsayılan",
            "dry_run": True,
        }

    stop = threading.Event()
    lock = threading.Lock()
    state = {"done": 0, "written": 0, "errors": 0, "consecutive": 0, "cost": 0.0, "stopped": ""}
    log_path = root / task / "cli_runs.jsonl"
    workdir = Path(tempfile.mkdtemp(prefix="judge_cli_"))  # proje dışı: CLAUDE.md yüklenmesin
    running: set[subprocess.Popen] = set()

    def halt(reason: str) -> None:
        """Kilit altında çağrılır."""
        if not stop.is_set():
            state["stopped"] = reason
            stop.set()
            for p in list(running):
                p.terminate()

    def one(k: int, group: list[dict]) -> None:
        if stop.is_set():
            return
        try:
            with lock:
                if stop.is_set():
                    return
                popen = subprocess.Popen(
                    command(claude, judge, prompt_for(group), root, effort),
                    cwd=workdir,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.DEVNULL,
                    text=True,
                )
                running.add(popen)
            try:
                stdout, stderr = popen.communicate(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                popen.kill()
                stdout, stderr = popen.communicate()
            finally:
                with lock:
                    running.discard(popen)
            proc = subprocess.CompletedProcess(popen.args, popen.returncode, stdout, stderr)
            info = _summary(proc)
            if popen.returncode is not None and popen.returncode < 0:  # sinyalle sonlandırıldı
                info["error"] = (info.get("error") or "") + " (durdurma sırasında sonlandırıldı)"
        except (OSError, subprocess.SubprocessError) as e:
            info = _summary(None, repr(e))
        if info.get("models") and MODEL_IDS[judge] not in info["models"]:
            info["is_error"] = True
            info["error"] = f"model uyuşmuyor: {info['models']} ≠ {MODEL_IDS[judge]}"
            info["wrong_model"] = True
            for x in group:  # yanlış modelin cevabı kullanılmaz; silinmez, kenara alınır
                a = Path(x["answer"])
                if a.exists():
                    a.rename(a.with_name(f"{a.stem}.wrong_model.json"))
        written = [_item_id(x) for x in group if Path(x["answer"]).exists()]
        missing = [_item_id(x) for x in group if not Path(x["answer"]).exists()]
        note = f"cli; maliyet karşılığı {info.get('cost_usd')} $; tur {info.get('turns')}"
        note += f"; effort {effort or 'varsayılan'}"
        if missing:
            note += f"; cevapsız: {' '.join(missing)}"
        if info["is_error"]:
            note += f"; hata: {info.get('error', '')[:200]}"
        if written:
            log_batch(root, task, log_judge, written, note)
        with lock:
            with log_path.open("a", encoding="utf-8") as f:
                entry = {
                    "at": datetime.now(UTC).isoformat(timespec="seconds"),
                    "judge": log_judge,
                    "items": [_item_id(x) for x in group],
                    "written": len(written),
                    "effort": effort or "varsayılan",
                    **info,
                }
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            state["done"] += 1
            state["written"] += len(written)
            state["cost"] += info.get("cost_usd") or 0.0
            if info["is_error"] or missing:
                state["errors"] += 1
                state["consecutive"] += 1
                text = str(info.get("error", "")) or str(info.get("result_tail", ""))
                if info.get("wrong_model"):
                    halt(text)
                elif LIMIT.search(text):
                    halt("kota/limit: " + text[:200])
                elif state["consecutive"] >= 3:
                    halt("art arda 3 hatalı grup: " + text[:200])
            else:
                state["consecutive"] = 0
            say(
                f"[{state['done']}/{len(groups)}] grup {k}: {len(written)}/{len(group)} cevap, "
                f"{info.get('cost_usd')} $, {info.get('turns')} tur"
                + (f" — HATA: {info.get('error', '')[:120]}" if info["is_error"] else "")
            )

    with ThreadPoolExecutor(max_workers=parallel) as ex:
        for k, g in enumerate(groups, 1):
            ex.submit(one, k, g)

    status = validate(root, task, judge, repeat)
    counts: dict[str, int] = {}
    for s in status.values():
        counts[s["state"]] = counts.get(s["state"], 0) + 1
    return {
        "groups": len(groups),
        "groups_run": state["done"],
        "answers_written": state["written"],
        "error_groups": state["errors"],
        "cost_usd": round(state["cost"], 3),
        "effort": effort or "varsayılan",
        "stopped": state["stopped"],
        "validate": counts,
        "left": len(pending(root, task, judge, subset, 10**9)),
    }
