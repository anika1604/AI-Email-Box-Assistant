export const mockThreads = [
  {
    id: "1",
    subject: "Project Alpha — Final Deadline",
    sender: "Sarah Chen",
    email: "sarah.chen@company.com",
    preview: "We need to finalize the project deliverables by Friday.",
    timestamp: "9:42 AM",
    importance: "high",
    summary:
      "The Project Alpha team needs to finalize the remaining deliverables before Friday's deadline. Sarah is asking for confirmation of the final report and deployment checklist.",
    tasks: [
      {
        id: "t1",
        title: "Finalize the project report",
        deadline: "Aug 14, 2026",
        completed: false,
      },
      {
        id: "t2",
        title: "Review deployment checklist",
        deadline: "Aug 14, 2026",
        completed: false,
      },
    ],
    draftReply:
      "Hi Sarah,\n\nThanks for the update. I'll finalize the project report and review the deployment checklist before Friday.\n\nBest,\nArnab",
  },
  {
    id: "2",
    subject: "Client Meeting — Tomorrow at 10 AM",
    sender: "Michael Roberts",
    email: "michael.roberts@company.com",
    preview: "Just confirming our meeting scheduled for tomorrow.",
    timestamp: "8:15 AM",
    importance: "high",
    summary:
      "Michael is confirming tomorrow's client meeting and asks everyone to prepare the latest product metrics and discussion points.",
    tasks: [
      {
        id: "t3",
        title: "Prepare latest product metrics",
        deadline: "Aug 13, 2026",
        completed: false,
      },
      {
        id: "t4",
        title: "Prepare client discussion points",
        deadline: "Aug 13, 2026",
        completed: true,
      },
    ],
    draftReply:
      "Hi Michael,\n\nConfirmed. I'll prepare the latest product metrics and discussion points before the meeting.\n\nRegards,\nArnab",
  },
  {
    id: "3",
    subject: "Design Review Feedback",
    sender: "Emily Watson",
    email: "emily.watson@company.com",
    preview: "I've added my feedback to the latest dashboard designs.",
    timestamp: "Yesterday",
    importance: "medium",
    summary:
      "Emily has reviewed the latest dashboard designs and provided feedback on navigation, accessibility, and visual hierarchy.",
    tasks: [
      {
        id: "t5",
        title: "Review design feedback",
        deadline: "Aug 15, 2026",
        completed: false,
      },
    ],
    draftReply:
      "Hi Emily,\n\nThanks for reviewing the designs. I'll go through your feedback and incorporate the changes.\n\nBest,\nArnab",
  },
  {
    id: "4",
    subject: "Weekly Team Newsletter",
    sender: "People & Culture",
    email: "updates@company.com",
    preview: "Here are this week's company updates and announcements.",
    timestamp: "Yesterday",
    importance: "low",
    summary:
      "The weekly newsletter contains general company announcements, team updates, and upcoming events.",
    tasks: [],
    draftReply: "No reply is required for this email.",
  },
  {
    id: "5",
    subject: "Updated Security Policy",
    sender: "IT Security",
    email: "security@company.com",
    preview: "Please review the updated security policy by the end of the week.",
    timestamp: "Mon",
    importance: "medium",
    summary:
      "The IT Security team has published an updated security policy and requests employees to review the changes before the end of the week.",
    tasks: [
      {
        id: "t6",
        title: "Review updated security policy",
        deadline: "Aug 16, 2026",
        completed: false,
      },
    ],
    draftReply:
      "Hi Team,\n\nThanks for sharing the updated policy. I'll review the changes before the deadline.\n\nRegards,\nArnab",
  },
];