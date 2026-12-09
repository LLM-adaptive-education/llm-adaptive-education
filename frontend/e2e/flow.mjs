// Uçtan uca akış denemesi. Makinedeki Chrome'u kullanır.
// Önce iki sunucu çalışıyor olmalı: `make dev-backend` ve `make dev-frontend`.
// Kullanım: node e2e/flow.mjs [ekran_görüntüsü_klasörü]
// Gerçek LLM ile bekleme süreleri yetmez: E2E_TIMEOUT_SCALE=10 gibi bir çarpan verin.
import { mkdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { chromium } from "playwright-core";

const BASE = process.env.E2E_BASE ?? "http://localhost:5173";
const SCALE = Number(process.env.E2E_TIMEOUT_SCALE ?? 1);
const wait = (ms) => ({ timeout: ms * SCALE });
const out = process.argv[2] ?? join(tmpdir(), "proje-a-e2e");
mkdirSync(out, { recursive: true });

const source = join(out, "fotosentez.txt");
writeFileSync(
  source,
  "Fotosentez bitkilerin ışık enerjisiyle glikoz üretmesidir.\n\n" +
    "Klorofil kırmızı ve mavi ışığı soğurur, yeşil ışığı yansıtır.\n\n" +
    "Fotosentezde karbondioksit ve su kullanılır, oksijen açığa çıkar.\n",
);

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
page.on("pageerror", (e) => console.error("sayfa hatası:", e.message));
let n = 0;
const shot = async (name) => {
  const file = join(out, `${String(++n).padStart(2, "0")}_${name}.png`);
  await page.waitForTimeout(900); // giriş animasyonları bitsin
  await page.screenshot({ path: file, fullPage: true });
  console.log("ekran:", file);
};

await page.goto(`${BASE}/?fast=1`);

// 1. Tanıma testi: karşılama, sonra her ekranda bir soru
await page.getByRole("button", { name: "Başlayalım", exact: true }).click();
const pick = (name) => page.getByRole("radio", { name, exact: true }).click();
await shot("rehber_secimi");
await pick("Erkek öğretmen"); // rehber avatar; seçimle ilerler, bütün akışta bu avatar görünür
await page.getByLabel("Sana nasıl hitap edeyim?").fill("Ece");
await shot("tanima_testi");
await page.getByRole("button", { name: "Devam", exact: true }).click();
await pick("13–17"); // tek seçimli sorular seçimle ilerler
await pick("Lise");
await page.getByRole("button", { name: "Geç", exact: true }).click(); // alan (isteğe bağlı)
await page.getByRole("button", { name: "Spor", exact: true }).click();
await page.getByRole("button", { name: "Müzik", exact: true }).click();
await page.getByRole("button", { name: "Devam", exact: true }).click();
await page.getByRole("button", { name: "Geç", exact: true }).click(); // en sevdikleri (isteğe bağlı)
await pick("Örneklerle");
await pick("Samimi ama ciddi");
await pick("Orta");
await pick("Temel bilgim varsa hızlı geçerim");
await page.getByRole("button", { name: "Kaydet ve başla", exact: true }).click();

// 2. Konu
await page.getByText("bugün ne öğrenelim?").waitFor();
await page.getByLabel("Konu", { exact: true }).fill("Fotosentez");
await page.locator('input[type="file"]').setInputFiles(source);
await shot("konu");
await page.getByRole("button", { name: "Dersimi hazırla", exact: true }).click();

// 3. Konu hazırlığı: bulunan kavramlar → ön test
await page.getByRole("button", { name: "Isınmaya geç", exact: true }).waitFor(wait(30000));
await shot("konu_hazir");
await page.getByRole("button", { name: "Isınmaya geç", exact: true }).click();
await page.getByText("kısa bir ısınma").waitFor(wait(30000));
await shot("on_test_giris");
await page.getByRole("button", { name: "Başla", exact: true }).click();
let q = 0;
while (await page.locator(".option").first().isVisible().catch(() => false)) {
  if (q === 0) await shot("on_test_soru");
  if (q === 1) await page.getByRole("button", { name: "Bilmiyorum", exact: true }).click(); // boş cevap
  else await page.locator(".option").nth(1).click(); // şıklar karıştırılır (P5): cevap doğru da yanlış da olabilir
  q++;
  await page.waitForTimeout(450);
}
console.log("ön test soruları:", q);

// 4. Ders: konu başlıkları, sonra oynatma
const play = page.getByRole("button", { name: "Derse başla", exact: true });
await play.waitFor(wait(30000));
await page.waitForFunction(() => !document.querySelector(".overlay-panel button")?.hasAttribute("disabled"), null, wait(30000));
await shot("ders_hazir");
await play.click(wait(30000));
await page.waitForTimeout(1500);
await shot("ders_oynuyor");

// 5. Son test
await page.getByText("Dersi bitirdin").waitFor(wait(120000));
await shot("son_test_giris");
await page.getByRole("button", { name: "Başla", exact: true }).click();
while (await page.locator(".option").first().isVisible().catch(() => false)) {
  await page.locator(".option").first().click();
  await page.waitForTimeout(450);
}

// 6. Sonuç (açık ve koyu tema)
await page.getByText("Tebrikler").waitFor(wait(30000));
await shot("sonuc");
await page.getByRole("button", { name: "Koyu temaya geç", exact: true }).click();
await shot("sonuc_koyu");
console.log("akış tamamlandı");
await browser.close();
