// Current release.
import { queue } from "./queue";

export async function scheduleReminder(appt: Appointment) {
  await queue.add(
    "send-reminder",
    { appointmentId: appt.id, phone: appt.phone },
    { delay: appt.startsAt.getTime() - Date.now() - 24 * 3600 * 1000 },
  );
}
