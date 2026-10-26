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
  await page.screenshot({ path: file, fullPage: true });
  console.log("ekran:", file);
};

await page.goto(`${BASE}/?fast=1`);

// 1. Tanıma testi
await page.getByText("Seni biraz tanıyalım").waitFor();
await page.getByLabel("Sana nasıl hitap edelim?").fill("Ece");
for (const label of ["13–17", "Lise", "Spor", "Müzik", "Örneklerle", "Samimi ama ciddi", "Orta", "Temel bilgim varsa hızlı geçerim"]) {
  await page.getByText(label, { exact: true }).click();
}
await shot("tanima_testi");
await page.getByRole("button", { name: "Kaydet ve devam et" }).click();

// 2. Konu
await page.getByText("Ne öğrenmek istiyorsun?").waitFor();
await page.getByLabel("Konu", { exact: true }).fill("Fotosentez");
await page.locator('input[type="file"]').setInputFiles(source);
await shot("konu");
await page.getByRole("button", { name: "Dersi hazırla" }).click();

// 3. Konu hazırlığı → ön test
await page.getByText("Seni tanımak için birkaç soru").waitFor(wait(30000));
await shot("on_test_giris");
await page.getByRole("button", { name: "Başla" }).click();
let q = 0;
while (await page.locator(".option").first().isVisible().catch(() => false)) {
  if (q === 0) await shot("on_test_soru");
  await page.locator(".option").nth(1).click(); // mock'ta doğru şık ilk sırada → yanlış cevap
  q++;
  await page.waitForTimeout(150);
}
console.log("ön test soruları:", q);

// 4. Ders
await page.getByRole("button", { name: "Başlat" }).waitFor(wait(30000));
await shot("ders_hazir");
await page.getByRole("button", { name: "Başlat" }).click(wait(30000));
await page.waitForTimeout(1500);
await shot("ders_oynuyor");

// 5. Son test
await page.getByText("Neler öğrendin?").waitFor(wait(120000));
await shot("son_test_giris");
await page.getByRole("button", { name: "Başla" }).click();
while (await page.locator(".option").first().isVisible().catch(() => false)) {
  await page.locator(".option").first().click();
  await page.waitForTimeout(150);
}

// 6. Sonuç
await page.getByText("Sonuçların").waitFor(wait(30000));
await shot("sonuc");
console.log("akış tamamlandı");
await browser.close();
