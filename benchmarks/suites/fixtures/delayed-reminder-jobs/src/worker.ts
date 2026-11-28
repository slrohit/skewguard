// Proposed worker (replaces worker.prev.ts in the same release).
import { Worker } from "bullmq";

new Worker("reminders", async (job) => {
  const { channel, contact } = job.data;
  if (channel === "email") return sendEmail(contact.email, job.data.appointmentId);
  return sendSms(contact.phone, job.data.appointmentId);
});
