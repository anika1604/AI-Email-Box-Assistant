import { useEffect, useMemo, useState } from "react";
import {
  Search,
  Inbox,
  Star,
  CheckSquare,
  Clock3,
  Copy,
  Check,
  Send,
  User,
  Mail,
  AlertCircle,
} from "lucide-react";
import "./App.css";

import { getThreads, getThread, processThread, processAll } from "./api";

/* =====================================================
   IMPORTANCE BADGE
   Keep this OUTSIDE App()
===================================================== */

function ImportanceBadge({ importance }) {
  return (
    <span
      className={`importance-badge ${importance || "low"}`}
    >
      {importance || "low"}
    </span>
  );
}

/* =====================================================
   IMPORTANCE RANK
   Keep this OUTSIDE App()
===================================================== */

const importanceRank = {
  high: 3,
  medium: 2,
  low: 1,
};

/* =====================================================
   MAIN APP
===================================================== */

function App() {
  const [threads, setThreads] = useState([]);
  const [selectedThread, setSelectedThread] = useState(null);

  const [activeView, setActiveView] = useState("inbox");
  const [search, setSearch] = useState("");

  const [loading, setLoading] = useState(true);
  const [loadingThread, setLoadingThread] = useState(false);
  const [processingAI, setProcessingAI] = useState(false);

  const [error, setError] = useState("");

  const [draft, setDraft] = useState("");
  const [copied, setCopied] = useState(false);

  /* =====================================================
     LOAD THREADS
  ===================================================== */

  useEffect(() => {
    async function loadThreads() {
      try {
        setLoading(true);
        setError("");

        const data = await getThreads();

        setThreads(data);

        if (data.length > 0) {
          setSelectedThread(data[0]);
          setDraft(data[0].draftReply || "");
        }
      } catch (err) {
        console.error(err);
        setError("Unable to load inbox.");
      } finally {
        setLoading(false);
      }
    }

    loadThreads();
  }, []);

  /* =====================================================
     FILTER + SEARCH + SORT
  ===================================================== */

  const filteredThreads = useMemo(() => {
    const query = search.toLowerCase().trim();

    let result = [...threads];

    /* IMPORTANT VIEW */

    if (activeView === "important") {
      result = result.filter(
        (thread) => thread.importance === "high"
      );
    }

    /* TASKS VIEW */

    if (activeView === "tasks") {
      result = result.filter(
        (thread) =>
          thread.tasks &&
          thread.tasks.length > 0
      );
    }

    /* SEARCH */

    if (query) {
      result = result.filter((thread) => {
        const subject =
          thread.subject?.toLowerCase() || "";

        const sender =
          thread.sender?.toLowerCase() || "";

        const summary =
          thread.summary?.toLowerCase() || "";

        return (
          subject.includes(query) ||
          sender.includes(query) ||
          summary.includes(query)
        );
      });
    }

    /* HIGH → MEDIUM → LOW */

    result.sort(
      (a, b) =>
        importanceRank[b.importance] -
        importanceRank[a.importance]
    );

    return result;
  }, [threads, activeView, search]);

  /* =====================================================
     RUN AI PROCESS ALL
  ===================================================== */

  async function handleProcessAll() {
    try {
      setProcessingAI(true);
      setError("");

      const updated = await processAll();
      setThreads(updated);

      if (selectedThread) {
        const found = updated.find((t) => t.id === selectedThread.id);
        if (found) {
          setSelectedThread(found);
          setDraft(found.draftReply || "");
        }
      }
    } catch (err) {
      console.error(err);
      setError("Failed to run AI analysis on all threads.");
    } finally {
      setProcessingAI(false);
    }
  }

  /* =====================================================
     SELECT THREAD
  ===================================================== */

  async function handleSelectThread(id) {
    try {
      setLoadingThread(true);
      setError("");
      setCopied(false);

      let thread = await getThread(id);

      if (!thread) {
        setError("Thread not found.");
        return;
      }

      setSelectedThread(thread);
      setDraft(thread.draftReply || "");

      // If thread has no summary, run AI processing automatically!
      if (!thread.summary) {
        setProcessingAI(true);
        try {
          const processed = await processThread(id);
          setSelectedThread(processed);
          setDraft(processed.draftReply || "");
          setThreads((prev) =>
            prev.map((t) => (t.id === id ? processed : t))
          );
        } catch (aiErr) {
          console.error("AI processing error:", aiErr);
        } finally {
          setProcessingAI(false);
        }
      }
    } catch (err) {
      console.error(err);
      setError("Unable to open this thread.");
    } finally {
      setLoadingThread(false);
    }
  }

  /* =====================================================
     CHANGE SIDEBAR VIEW
  ===================================================== */

  function handleViewChange(view) {
    setActiveView(view);
    setSearch("");

    let result = [...threads];

    if (view === "important") {
      result = result.filter(
        (thread) => thread.importance === "high"
      );
    }

    if (view === "tasks") {
      result = result.filter(
        (thread) =>
          thread.tasks &&
          thread.tasks.length > 0
      );
    }

    result.sort(
      (a, b) =>
        importanceRank[b.importance] -
        importanceRank[a.importance]
    );

    if (result.length > 0) {
      handleSelectThread(result[0].id);
    } else {
      setSelectedThread(null);
    }
  }

  /* =====================================================
     COPY DRAFT
  ===================================================== */

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(draft);

      setCopied(true);

      setTimeout(() => {
        setCopied(false);
      }, 2000);
    } catch (err) {
      console.error(err);
      setError("Could not copy the draft.");
    }
  }

  /* =====================================================
     FORMAT DEADLINE
  ===================================================== */

  function formatDeadline(deadline) {
    if (!deadline) {
      return "No deadline";
    }

    const date = new Date(deadline);

    if (Number.isNaN(date.getTime())) {
      return deadline;
    }

    return date.toLocaleString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "numeric",
      minute: "2-digit",
    });
  }

  /* =====================================================
     LOADING SCREEN
  ===================================================== */

  if (loading) {
    return (
      <div className="app-loading">
        <div className="loading-spinner"></div>
        <p>Loading inbox...</p>
      </div>
    );
  }

  /* =====================================================
     MAIN UI
  ===================================================== */

  return (
    <div className="app">

      {/* =================================================
          SIDEBAR
      ================================================= */}

      <aside className="sidebar">

        {/* BRAND */}

        <div className="brand">

          <div className="brand-icon">
            <Mail size={20} />
          </div>

          <div>
            <h2>MailPilot</h2>
            <span>AI Email Assistant</span>
          </div>

        </div>

        {/* NAVIGATION */}

        <nav className="sidebar-nav">

          {/* INBOX */}

          <button
            className={
              activeView === "inbox"
                ? "nav-item active"
                : "nav-item"
            }
            onClick={() =>
              handleViewChange("inbox")
            }
          >
            <Inbox size={18} />

            <span>Inbox</span>

            <span className="nav-count">
              {threads.length}
            </span>
          </button>

          {/* TASKS */}

          <button
            className={
              activeView === "tasks"
                ? "nav-item active"
                : "nav-item"
            }
            onClick={() =>
              handleViewChange("tasks")
            }
          >
            <CheckSquare size={18} />

            <span>Tasks</span>

            <span className="nav-count">
              {
                threads.filter(
                  (thread) =>
                    thread.tasks &&
                    thread.tasks.length > 0
                ).length
              }
            </span>
          </button>

          {/* IMPORTANT */}

          <button
            className={
              activeView === "important"
                ? "nav-item active"
                : "nav-item"
            }
            onClick={() =>
              handleViewChange("important")
            }
          >
            <Star size={18} />

            <span>Important</span>

            <span className="nav-count">
              {
                threads.filter(
                  (thread) =>
                    thread.importance === "high"
                ).length
              }
            </span>
          </button>

        </nav>

        {/* SIDEBAR FOOTER */}

        <div className="sidebar-footer">

          <div className="status-dot"></div>

          <span>AI Assistant Ready</span>

        </div>

      </aside>

      {/* =================================================
          MAIN CONTENT
      ================================================= */}

      <main className="main-content">

        {/* HEADER */}

        <header className="page-header">

          <div>

            <h1>
              {activeView === "inbox"
                ? "Inbox"
                : activeView === "tasks"
                ? "Tasks"
                : "Important"}
            </h1>

            <p>
              {activeView === "inbox" &&
                "Your recent conversations, prioritized by importance."}

              {activeView === "tasks" &&
                "Conversations containing extracted tasks and deadlines."}

              {activeView === "important" &&
                "High-priority conversations that need your attention."}
            </p>

          </div>

          <div className="header-stats" style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>

            <button
              onClick={handleProcessAll}
              disabled={processingAI}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '8px 16px',
                borderRadius: '8px',
                background: processingAI ? '#475569' : 'linear-gradient(135deg, #6366f1 0%, #a855f7 100%)',
                color: '#ffffff',
                border: 'none',
                fontWeight: '600',
                fontSize: '13px',
                cursor: processingAI ? 'not-allowed' : 'pointer',
                boxShadow: '0 2px 8px rgba(99, 102, 241, 0.3)',
                transition: 'all 0.2s ease',
              }}
            >
              <Send size={14} />
              {processingAI ? "Running AI Pipeline..." : "⚡ Run AI Pipeline (All)"}
            </button>

            <span>
              {filteredThreads.length}{" "}
              {filteredThreads.length === 1
                ? "conversation"
                : "conversations"}
            </span>

          </div>

        </header>

        {/* ERROR */}

        {error && (
          <div className="error-banner">

            <AlertCircle size={17} />

            <span>{error}</span>

          </div>
        )}

        {/* SEARCH */}

        <div className="search-container">

          <Search size={18} />

          <input
            type="text"
            placeholder="Search conversations..."
            value={search}
            onChange={(e) =>
              setSearch(e.target.value)
            }
          />

        </div>

        {/* =================================================
            DASHBOARD
        ================================================= */}

        <div className="dashboard">

          {/* =================================================
              THREAD LIST
          ================================================= */}

          <section className="thread-list">

            <div className="section-header">

              <span>Conversations</span>

            </div>

            {filteredThreads.length === 0 ? (

              <div className="empty-state">

                <Mail size={32} />

                <h3>No conversations</h3>

                <p>
                  There are no conversations matching
                  this view.
                </p>

              </div>

            ) : (

              <div className="threads">

                {filteredThreads.map((thread) => (

                  <button
                    key={thread.id}
                    className={
                      selectedThread?.id === thread.id
                        ? "thread-card selected"
                        : "thread-card"
                    }
                    onClick={() =>
                      handleSelectThread(thread.id)
                    }
                  >

                    {/* THREAD TOP */}

                    <div className="thread-card-top">

                      <div className="sender">

                        <div className="mini-avatar">
                          {thread.sender
                            ?.charAt(0)
                            .toUpperCase() || "?"}
                        </div>

                        <span>
                          {thread.sender}
                        </span>

                      </div>

                      <ImportanceBadge
                        importance={
                          thread.importance
                        }
                      />

                    </div>

                    {/* SUBJECT */}

                    <div className="thread-subject">
                      {thread.subject}
                    </div>

                    {/* SUMMARY */}

                    <div className="thread-preview">
                      {thread.summary}
                    </div>

                    {/* BOTTOM */}

                    <div className="thread-card-bottom">

                      <div>

                        {thread.tasks?.length > 0 && (

                          <span className="task-indicator">

                            <CheckSquare size={14} />

                            {thread.tasks.length}{" "}
                            {thread.tasks.length === 1
                              ? "task"
                              : "tasks"}

                          </span>

                        )}

                      </div>

                      <span>
                        {thread.timestamp}
                      </span>

                    </div>

                  </button>

                ))}

              </div>

            )}

          </section>

          {/* =================================================
              THREAD DETAIL
          ================================================= */}

          <section className="thread-detail">

            {loadingThread ? (

              <div className="detail-loading">

                <div className="loading-spinner"></div>

                <p>
                  Opening conversation...
                </p>

              </div>

            ) : !selectedThread ? (

              <div className="detail-empty">

                <Mail size={42} />

                <h2>
                  Select a conversation
                </h2>

                <p>
                  Choose an email from the list to
                  view its AI-generated insights.
                </p>

              </div>

            ) : (

              <>

                {/* =================================================
                    DETAIL HEADER
                ================================================= */}

                <div className="detail-header">

                  <div>

                    <div className="detail-title-row">

                      <h2>
                        {selectedThread.subject}
                      </h2>

                      <ImportanceBadge
                        importance={
                          selectedThread.importance
                        }
                      />

                    </div>

                    <div className="detail-sender">

                      <User size={15} />

                      <span>
                        {selectedThread.sender}
                      </span>

                    </div>

                  </div>

                </div>

                {/* =================================================
                    AI SUMMARY
                ================================================= */}

                <section className="detail-section">

                  <div className="section-heading">

                    <div>

                      <div className="section-label">

                        <Mail size={16} />

                        AI SUMMARY

                      </div>

                      <h3>
                        Conversation overview
                      </h3>

                    </div>

                  </div>

                  <div className="summary-box">

                    <p>
                      {selectedThread.summary}
                    </p>

                  </div>

                  {/* IMPORTANCE REASON */}

                  {selectedThread.importanceReason && (

                    <div className="importance-reason">

                      <strong>
                        Why this matters:
                      </strong>{" "}

                      {selectedThread.importanceReason}

                    </div>

                  )}

                </section>

                {/* =================================================
                    EXTRACTED TASKS
                ================================================= */}

                <section className="detail-section">

                  <div className="section-heading">

                    <div>

                      <div className="section-label">

                        <CheckSquare size={16} />

                        EXTRACTED TASKS

                      </div>

                      <h3>

                        {selectedThread.tasks?.length || 0}{" "}

                        action items

                      </h3>

                    </div>

                  </div>

                  {selectedThread.tasks?.length > 0 ? (

                    <div className="tasks-list">

                      {selectedThread.tasks.map(
                        (task, index) => (

                          <div
                            className="task-item"
                            key={`${selectedThread.id}-task-${index}`}
                          >

                            {/* CHECKBOX */}

                            <div className="task-checkbox">
                              <Check size={13} />
                            </div>

                            {/* TASK */}

                            <div className="task-info">

                              <strong>
                                {task.description}
                              </strong>

                              <span>

                                <Clock3 size={13} />

                                {task.deadline
                                  ? `Due ${formatDeadline(
                                      task.deadline
                                    )}`
                                  : "No deadline"}

                              </span>

                            </div>

                            {/* STATUS */}

                            <span className="task-status pending">
                              Pending
                            </span>

                          </div>

                        )
                      )}

                    </div>

                  ) : (

                    <div className="no-tasks">

                      No action items were extracted
                      from this thread.

                    </div>

                  )}

                </section>

                {/* =================================================
                    DRAFT REPLY
                ================================================= */}

                <section className="detail-section draft-section">

                  <div className="section-heading">

                    <div>

                      <div className="section-label">

                        <Send size={16} />

                        DRAFT REPLY

                      </div>

                      <h3>
                        Edit before sending
                      </h3>

                    </div>

                  </div>

                  <textarea
                    value={draft}
                    onChange={(e) =>
                      setDraft(e.target.value)
                    }
                    placeholder="Write your reply..."
                  />

                  <div className="draft-actions">

                    <button
                      className="copy-button"
                      onClick={handleCopy}
                    >

                      {copied ? (
                        <>
                          <Check size={16} />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy size={16} />
                          Copy
                        </>
                      )}

                    </button>

                  </div>

                </section>

              </>

            )}

          </section>

        </div>

      </main>

    </div>
  );
}

export default App;