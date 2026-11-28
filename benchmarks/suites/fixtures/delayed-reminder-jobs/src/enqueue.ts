// Proposed: payload gains `channel`; `phone` moves under `contact`.
import { queue } from "./queue";

export async function scheduleReminder(appt: Appointment) {
  await queue.add(
    "send-reminder",
    { appointmentId: appt.id, channel: appt.preferredChannel, contact: { phone: appt.phone, email: appt.email } },
    { delay: appt.startsAt.getTime() - Date.now() - 24 * 3600 * 1000 },
  );
}
