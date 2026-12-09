import { useCallback, useEffect, useState } from "react";
import {
  createLesson,
  getLearner,
  getPostTest,
  getPreTest,
  submitPostTest,
  submitPreTest,
  type TopicMode,
} from "./api/client";
import { AvatarCharacterContext, toAvatarCharacter } from "./components/Avatar/character";
import { Guide } from "./components/Guide/Guide";
import { ThemeToggle } from "./components/ThemeToggle/ThemeToggle";
import { t } from "./i18n";
import { DevExample } from "./screens/DevExample";
import { DevLesson } from "./screens/DevLesson";
import { LessonScreen } from "./screens/LessonScreen";
import { ProfileForm } from "./screens/ProfileForm";
import { ResultsScreen } from "./screens/ResultsScreen";
import { TestRunner } from "./screens/TestRunner";
import { TopicForm } from "./screens/TopicForm";
import { TopicProgress } from "./screens/TopicProgress";
import type { Answer, LearnerProfile, PublicAssessment, Results } from "./types/generated/schemas";
import "./screens/screens.css";

/** Kullanıcı akışı: tanıma testi (bir kez) → konu → konu hazırlığı → ön test → ders →
 *  son test → sonuç. Geliştirme için örnek ders sayfası: `?example=1`; hazır bir dersi oynatmak
 *  için `?lesson=<id>`. */
type Screen =
  | { name: "loading" }
  | { name: "profile" }
  | { name: "topic" }
  | { name: "topicProgress"; topicId: string; topic: string; mode: TopicMode }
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

function Header({ nickname }: { nickname?: string }) {
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brand-mark" aria-hidden>●</span>
        {t("app.title")}
      </div>
      <div className="topbar-right">
        {nickname && <span className="chip">{nickname}</span>}
        <ThemeToggle />
      </div>
    </header>
  );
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
      <main className="app wide">
        <Header />
        <DevLesson lessonId={LESSON} />
      </main>
    );
  }

  if (EXAMPLE) {
    return (
      <main className="app wide">
        <Header />
        <DevExample />
      </main>
    );
  }

  const learnerId = learner?.learner_id ?? "";
  const nickname = learner?.nickname ?? "";
  // Öğrencinin seçtiği rehber avatar bütün ekranlarda ve derste görünür.
  return (
    <AvatarCharacterContext value={toAvatarCharacter(learner?.avatar)}>
    <main className={screen.name === "lesson" ? "app wide" : "app"}>
      <Header nickname={nickname} />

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
        <TopicForm nickname={nickname} onCreated={(topicId, topic, mode) => setScreen({ name: "topicProgress", topicId, topic, mode })} />
      )}

      {screen.name === "topicProgress" && (
        <TopicProgress
          topicId={screen.topicId}
          topic={screen.topic}
          mode={screen.mode}
          learner={learner}
          onReady={() => topicReady(screen.topicId)}
          onError={fail}
        />
      )}

      {screen.name === "preTest" && (
        <TestRunner
          key={screen.test.id}
          test={screen.test}
          nickname={nickname}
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
          learner={learner}
          onFinished={() => lessonFinished(screen.topicId)}
          onError={fail}
        />
      )}

      {screen.name === "postTest" && (
        <TestRunner
          key={screen.test.id}
          test={screen.test}
          nickname={nickname}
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
        <ResultsScreen results={screen.results} nickname={nickname} onNewTopic={() => setScreen({ name: "topic" })} />
      )}

      {screen.name === "error" && (
        <div className="card">
          <Guide>
            <p>{t("error.title")}</p>
          </Guide>
          <p role="alert" className="notice small">{t("error.generic", { message: screen.message })}</p>
          <div className="actions">
            <span className="spacer" />
            <button type="button" className="button primary" onClick={() => setScreen({ name: "topic" })}>{t("error.retry")}</button>
          </div>
        </div>
      )}
    </main>
    </AvatarCharacterContext>
  );
}
