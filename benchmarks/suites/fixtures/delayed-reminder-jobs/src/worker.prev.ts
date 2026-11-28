import { Worker } from "bullmq";

new Worker("reminders", async (job) => {
  return sendSms(job.data.phone, job.data.appointmentId);
});
