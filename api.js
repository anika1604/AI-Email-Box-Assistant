const API_BASE_URL = "http://localhost:8000";

/*
  Convert the teammates' shared schema into the
  structure expected by the React frontend.
*/
function normalizeThread(thread) {
  return {
    id: thread.thread_id,

    subject: thread.subject || "No subject",

    // Sender of the first/original message
    sender:
      thread.messages?.[0]?.from ||
      thread.participants?.[0] ||
      "Unknown",

    email:
      thread.messages?.[0]?.from ||
      thread.participants?.[0] ||
      "",

    importance: thread.importance || "low",

    importanceReason:
      thread.importance_reason || "",

    summary:
      thread.summary || "",

    tasks: Array.isArray(thread.tasks)
      ? thread.tasks
      : [],

    draftReply:
      thread.draft_reply || "",

    messages: Array.isArray(thread.messages)
      ? thread.messages
      : [],

    participants: Array.isArray(thread.participants)
      ? thread.participants
      : [],

    // Used by the frontend to display the date
    timestamp:
      thread.messages?.[0]?.date
        ? new Date(
            thread.messages[0].date
          ).toLocaleDateString()
        : "",
  };
}

/*
  GET /threads
*/
export async function getThreads() {
  try {
    const response = await fetch(
      `${API_BASE_URL}/threads`
    );

    if (!response.ok) {
      throw new Error("API unavailable");
    }

    const data = await response.json();

    if (!Array.isArray(data)) {
      throw new Error("Invalid threads response");
    }

    return data.map(normalizeThread);
  } catch (err) {
    console.log(
      "Backend unavailable — using empty thread list.",
      err
    );

    return [];
  }
}

/*
  GET /threads/:id
*/
export async function getThread(id) {
  try {
    const response = await fetch(
      `${API_BASE_URL}/threads/${id}`
    );

    if (!response.ok) {
      throw new Error("API unavailable");
    }

    const data = await response.json();

    return normalizeThread(data);
  } catch (err) {
    console.log(
      "Backend unavailable — could not fetch thread.",
      err
    );

    return null;
  }
}

/*
  POST /threads/:id/process — run AI pipeline on one thread
*/
export async function processThread(id) {
  const response = await fetch(
    `${API_BASE_URL}/threads/${id}/process`,
    { method: "POST" }
  );

  if (!response.ok) {
    throw new Error(`Failed to process thread ${id}`);
  }

  const data = await response.json();
  return normalizeThread(data);
}

/*
  POST /threads/process-all — run AI pipeline on all threads
*/
export async function processAll() {
  const response = await fetch(
    `${API_BASE_URL}/threads/process-all`,
    { method: "POST" }
  );

  if (!response.ok) {
    throw new Error("Failed to process all threads");
  }

  const data = await response.json();
  return data.map(normalizeThread);
}