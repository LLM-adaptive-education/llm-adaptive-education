import builtLesson from "../../shared/examples/built_lesson.example.json";
import type { BuiltLesson } from "./types/generated/schemas";

// Faz 0 yer tutucu: örnek BuiltLesson'ı üretilen tiplerle okur.
// LessonPlayer, TestRunner ve Avatar bileşenleri Faz 1'de eklenecek.
// JSON importu literal tipleri genişlettiği için `unknown` üzerinden çevrilir; örnek dosya
// backend testlerinde Pydantic ile doğrulanıyor.
const lesson = builtLesson as unknown as BuiltLesson;

export default function App() {
  return (
    <main className="app">
      <h1>{lesson.topic}</h1>
      <p>
        {lesson.segments.length} segment ·{" "}
        {lesson.segments.reduce((n, s) => n + s.scenes.length, 0)} sahne
      </p>
      <ol>
        {lesson.segments.map((s) => (
          <li key={s.segment_id}>
            {s.concept_id} — {s.depth}, hedef {s.target_duration_sec} sn
          </li>
        ))}
      </ol>
    </main>
  );
}
