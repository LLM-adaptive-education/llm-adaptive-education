import { useCallback, useEffect, useState } from "react";
import {
  createLesson,
  getLearner,
  getPostTest,
  getPreTest,
  submitPostTest,
  submitPreTest,
} from "./api/client";
import { t } from "./i18n";
import { DevExample } from "./screens/DevExample";
import { DevLesson } from "./screens/DevLesson";
import { JobProgress } from "./screens/JobProgress";
import { LessonScreen } from "./screens/LessonScreen";
import { ProfileForm } from "./screens/ProfileForm";
import { ResultsScreen } from "./screens/ResultsScreen";
import { TestRunner } from "./screens/TestRunner";
import { TopicForm } from "./screens/TopicForm";
import type { Answer, LearnerProfile, PublicAssessment, Results } from "./types/generated/schemas";
import "./screens/screens.css";

/** Kullanıcı akışı: tanıma testi (bir kez) → konu → konu hazırlığı → ön test → ders →
 *  son test → sonuç. Geliştirme için örnek ders sayfası: `?example=1`; hazır bir dersi oynatmak
 *  için `?lesson=<id>`. */
type Screen =
  | { name: "loading" }
  | { name: "profile" }
  | { name: "topic" }
  | { name: "topicProgress"; topicId: string }
  | { name: "preTest"; topicId: string; test: PublicAssessment }
  | { name: "lesson"; topicId: string; lessonId: string }
  | { name: "postTest"; topicId: string; test: PublicAssessment }
  | { name: "results"; results: Results }
  | { name: "error"; message: string };

const LEARNER_KEY = "proje_a.learner_id";
const EXAMPLE = new URLSearchParams(window.location.search).get("example") === "1";
const LESSON = new URLSearchParams(window.location.search).get("lesson");

function storedLearnerId(): string | null {
  try {
    return localStorage.getItem(LEARNER_KEY);
  } catch {
    return null;
  }
}

function storeLearnerId(id: string): void {
  try {
    localStorage.setItem(LEARNER_KEY, id);
  } catch {
    /* gizli pencere vb.: profil yalnızca bu oturumda kalır */
  }
}

export default function App() {
  const [screen, setScreen] = useState<Screen>(() =>
    storedLearnerId() ? { name: "loading" } : { name: "profile" },
  );
  const [learner, setLearner] = useState<LearnerProfile | null>(null);

  useEffect(() => {
    if (EXAMPLE || LESSON) return;
    const id = storedLearnerId();
    if (!id) return;
    getLearner(id).then(
      (p) => {
        setLearner(p);
        setScreen({ name: "topic" });
      },
      () => setScreen({ name: "profile" }),
    );
  }, []);

  const fail = useCallback((message: string) => setScreen({ name: "error", message }), []);
  const guard = useCallback(
    <T,>(p: Promise<T>) => p.catch((e: unknown) => fail(String(e instanceof Error ? e.message : e))),
    [fail],
  );

  const topicReady = useCallback(
    (topicId: string) =>
      void guard(getPreTest(topicId).then((test) => setScreen({ name: "preTest", topicId, test }))),
    [guard],
  );

  const lessonFinished = useCallback(
    (topicId: string) =>
      void guard(getPostTest(topicId).then((test) => setScreen({ name: "postTest", topicId, test }))),
    [guard],
  );

  if (LESSON) {
    return (
      <main className="app">
        <h1>{t("app.title")}</h1>
        <DevLesson lessonId={LESSON} />
      </main>
    );
  }

  if (EXAMPLE) {
    return (
      <main className="app">
        <h1>{t("app.title")}</h1>
        <DevExample />
      </main>
    );
  }

  const learnerId = learner?.learner_id ?? "";
  return (
    <main className="app">
      <header className="topbar">
        <h1>{t("app.title")}</h1>
        {learner && <span className="muted">{learner.nickname}</span>}
      </header>

      {screen.name === "loading" && <p className="muted">{t("common.loading")}</p>}

      {screen.name === "profile" && (
        <ProfileForm
          onDone={(p) => {
            storeLearnerId(p.learner_id);
            setLearner(p);
            setScreen({ name: "topic" });
          }}
        />
      )}

      {screen.name === "topic" && (
        <TopicForm onCreated={(topicId) => setScreen({ name: "topicProgress", topicId })} />
      )}

      {screen.name === "topicProgress" && (
        <JobProgress
          jobId={screen.topicId}
          title={t("topic.preparing")}
          onDone={() => topicReady(screen.topicId)}
          onError={fail}
        />
      )}

      {screen.name === "preTest" && (
        <TestRunner
          key={screen.test.id}
          test={screen.test}
          onSubmit={async (answers: Answer[]) => {
            await guard(
              submitPreTest(screen.topicId, learnerId, answers)
                .then(() => createLesson(screen.topicId, learnerId))
                .then((job) => setScreen({ name: "lesson", topicId: screen.topicId, lessonId: job.id })),
            );
          }}
        />
      )}

      {screen.name === "lesson" && (
        <LessonScreen
          lessonId={screen.lessonId}
          onFinished={() => lessonFinished(screen.topicId)}
          onError={fail}
        />
      )}

      {screen.name === "postTest" && (
        <TestRunner
          key={screen.test.id}
          test={screen.test}
          onSubmit={async (answers: Answer[]) => {
            await guard(
              submitPostTest(screen.topicId, learnerId, answers).then((results) =>
                setScreen({ name: "results", results }),
              ),
            );
          }}
        />
      )}

      {screen.name === "results" && (
        <ResultsScreen results={screen.results} onNewTopic={() => setScreen({ name: "topic" })} />
      )}

      {screen.name === "error" && (
        <div className="card">
          <p role="alert" className="error">{t("error.generic", { message: screen.message })}</p>
          <button className="primary" onClick={() => setScreen({ name: "topic" })}>{t("error.retry")}</button>
        </div>
      )}
    </main>
  );
}
