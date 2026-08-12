import mockThreads from "../shared/mock-data/threads.json";

const API_BASE_URL = "";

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

    /*
      Backend should return an array of threads.
    */
    if (!Array.isArray(data)) {
      throw new Error("Invalid threads response");
    }

    return data.map(normalizeThread);
  } catch  {
    console.log(
      "Backend unavailable — using teammates' mock data."
    );

    return mockThreads.map(normalizeThread);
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
  } catch  {
    console.log(
      "Backend unavailable — using teammates' mock data."
    );

    const thread = mockThreads.find(
      (thread) => thread.thread_id === id
    );

    return thread
      ? normalizeThread(thread)
      : null;
  }
}