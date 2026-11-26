// shared/json-schema/*.schema.json → src/types/generated/schemas.ts
// Bütün şemalar tek dosyada birleştirilir; ortak tipler bir kez tanımlanır.
// Elle düzenlenmez: `make schemas` ile yeniden üretilir.
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { compile } from "json-schema-to-typescript";

const here = dirname(fileURLToPath(import.meta.url));
const schemaDir = join(here, "..", "..", "shared", "json-schema");
const outFile = join(here, "..", "src", "types", "generated", "schemas.ts");

// Pydantic her alana `title` ekler; json-schema-to-typescript bunlardan gereksiz
// takma adlar (Id1, Stem…) üretir. Yalnızca tanımların (model, enum) kendi adı kalır.
// `properties` altındaki anahtarlar alan adıdır, şema anahtar kelimesi değil: adı `title`
// olan bir alan (ör. Source.title) silinmez.
function stripTitles(node, keep = false, isProperties = false) {
  if (Array.isArray(node)) return node.map((n) => stripTitles(n));
  if (node && typeof node === "object") {
    const out = {};
    for (const [k, v] of Object.entries(node)) {
      if (k === "title" && !keep && !isProperties) continue;
      out[k] = isProperties ? stripTitles(v) : stripTitles(v, false, k === "properties");
    }
    return out;
  }
  return node;
}

const defs = {};
const roots = {};
for (const file of readdirSync(schemaDir).filter((f) => f.endsWith(".schema.json")).sort()) {
  const { $defs = {}, ...root } = JSON.parse(readFileSync(join(schemaDir, file), "utf-8"));
  for (const [name, def] of Object.entries($defs)) {
    if (defs[name] && JSON.stringify(defs[name]) !== JSON.stringify(stripTitles(def, true))) {
      throw new Error(`Aynı adlı farklı tanım: ${name} (${file})`);
    }
    defs[name] = stripTitles(def, true);
  }
  defs[root.title] = stripTitles(root, true);
  roots[file.replace(".schema.json", "")] = { $ref: `#/$defs/${root.title}` };
}

const combined = {
  title: "Schemas",
  type: "object",
  properties: roots,
  additionalProperties: false,
  $defs: defs,
};

const ts = await compile(combined, "Schemas", {
  bannerComment:
    "/* Otomatik üretildi: shared/json-schema → `make schemas`. Elle düzenlemeyin. */",
  unreachableDefinitions: true,
  additionalProperties: false,
  style: { singleQuote: false },
});
writeFileSync(outFile, ts);
console.log(`yazıldı: frontend/src/types/generated/schemas.ts (${Object.keys(roots).length} kök şema)`);
