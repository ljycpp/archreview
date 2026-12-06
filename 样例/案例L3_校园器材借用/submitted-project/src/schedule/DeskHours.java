package schedule;

import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

public final class DeskHours {
    public record Session(String code, String serviceDesk, LocalDate day, LocalTime start, LocalTime end) {
        public Session {
            long minutes = Duration.between(start, end).toMinutes();
            if (minutes < 1 || minutes > 120) {
                throw new IllegalArgumentException("Session must cover 1 to 120 minutes.");
            }
        }
    }

    private static final String SHIFTS = """
        SES-001|Cedar Studio|2026-09-01|09:00|09:12
        SES-002|Science East|2026-09-02|10:20|10:50
        SES-003|North Gym|2026-09-03|11:40|12:15
        SES-004|Union Hall|2026-09-04|13:00|13:40
        SES-005|Arts Loft|2026-09-05|14:00|14:45
        SES-006|Maple Library|2026-09-06|15:20|16:10
        SES-007|Field House|2026-09-07|09:10|10:05
        SES-008|Design Lab|2026-09-08|10:30|11:30
        SES-009|South Court|2026-09-09|11:30|12:35
        SES-010|Orchard Annex|2026-09-10|12:50|14:00
        SES-011|Hillside Center|2026-09-11|14:10|14:35
        SES-012|Cedar Studio|2026-09-12|15:30|16:00
        SES-013|Science East|2026-09-13|09:00|09:35
        SES-014|North Gym|2026-09-14|10:20|11:00
        SES-015|Union Hall|2026-09-15|11:40|12:25
        SES-016|Arts Loft|2026-09-16|13:00|13:50
        SES-017|Maple Library|2026-09-17|14:00|14:55
        SES-018|Field House|2026-09-18|15:20|16:20
        SES-019|Design Lab|2026-09-19|09:10|10:15
        SES-020|South Court|2026-09-20|10:30|11:40
        SES-021|Orchard Annex|2026-09-21|11:30|11:55
        SES-022|Hillside Center|2026-09-22|12:50|13:20
        SES-023|Cedar Studio|2026-09-23|14:10|14:45
        SES-024|Science East|2026-09-24|15:30|16:10
        SES-025|North Gym|2026-09-25|09:00|09:45
        SES-026|Union Hall|2026-09-01|10:20|11:10
        SES-027|Arts Loft|2026-09-02|11:40|12:35
        SES-028|Maple Library|2026-09-03|13:00|14:00
        SES-029|Field House|2026-09-04|14:00|15:05
        SES-030|Design Lab|2026-09-05|15:20|16:30
        SES-031|South Court|2026-09-06|09:10|09:35
        SES-032|Orchard Annex|2026-09-07|10:30|11:00
        SES-033|Hillside Center|2026-09-08|11:30|12:05
        SES-034|Cedar Studio|2026-09-09|12:50|13:30
        SES-035|Science East|2026-09-10|14:10|14:55
        SES-036|North Gym|2026-09-11|15:30|16:20
        SES-037|Union Hall|2026-09-12|09:00|09:55
        SES-038|Arts Loft|2026-09-13|10:20|11:20
        SES-039|Maple Library|2026-09-14|11:40|12:45
        SES-040|Field House|2026-09-15|13:00|14:10
        SES-041|Design Lab|2026-09-16|14:00|14:25
        SES-042|South Court|2026-09-17|15:20|15:50
        SES-043|Orchard Annex|2026-09-18|09:10|09:45
        SES-044|Hillside Center|2026-09-19|10:30|11:10
        SES-045|Cedar Studio|2026-09-20|11:30|12:15
        SES-046|Science East|2026-09-21|12:50|13:40
        SES-047|North Gym|2026-09-22|14:10|15:05
        SES-048|Union Hall|2026-09-23|15:30|16:30
        SES-049|Arts Loft|2026-09-24|09:00|10:05
        SES-050|Maple Library|2026-09-25|10:20|11:30
        SES-051|Field House|2026-10-01|11:40|12:05
        SES-052|Design Lab|2026-10-02|13:00|13:30
        SES-053|South Court|2026-10-03|14:00|14:35
        SES-054|Orchard Annex|2026-10-04|15:20|16:00
        SES-055|Hillside Center|2026-10-05|09:10|09:55
        SES-056|Cedar Studio|2026-10-06|10:30|11:20
        SES-057|Science East|2026-10-07|11:30|12:25
        SES-058|North Gym|2026-10-08|12:50|13:50
        SES-059|Union Hall|2026-10-09|14:10|15:15
        SES-060|Arts Loft|2026-10-10|15:30|16:40
        SES-061|Maple Library|2026-10-11|09:00|09:25
        SES-062|Field House|2026-10-12|10:20|10:50
        SES-063|Design Lab|2026-10-13|11:40|12:15
        SES-064|South Court|2026-10-14|13:00|13:40
        SES-065|Orchard Annex|2026-10-15|14:00|14:45
        SES-066|Hillside Center|2026-10-16|15:20|16:10
        SES-067|Cedar Studio|2026-10-17|09:10|10:05
        SES-068|Science East|2026-10-18|10:30|11:30
        SES-069|North Gym|2026-10-19|11:30|12:35
        SES-070|Union Hall|2026-10-20|12:50|14:00
        SES-071|Arts Loft|2026-10-21|14:10|14:35
        SES-072|Maple Library|2026-10-22|15:30|16:00
        SES-073|Field House|2026-10-23|09:00|09:35
        SES-074|Design Lab|2026-10-24|10:20|11:00
        SES-075|South Court|2026-10-25|11:40|12:25
        SES-076|Orchard Annex|2026-10-01|13:00|13:50
        SES-077|Hillside Center|2026-10-02|14:00|14:55
        SES-078|Cedar Studio|2026-10-03|15:20|16:20
        SES-079|Science East|2026-10-04|09:10|10:15
        SES-080|North Gym|2026-10-05|10:30|11:40
        SES-081|Union Hall|2026-10-06|11:30|11:55
        SES-082|Arts Loft|2026-10-07|12:50|13:20
        SES-083|Maple Library|2026-10-08|14:10|14:45
        SES-084|Field House|2026-10-09|15:30|16:10
        SES-085|Design Lab|2026-10-10|09:00|09:45
        SES-086|South Court|2026-10-11|10:20|11:10
        SES-087|Orchard Annex|2026-10-12|11:40|12:35
        SES-088|Hillside Center|2026-10-13|13:00|14:00
        SES-089|Cedar Studio|2026-10-14|14:00|15:05
        SES-090|Science East|2026-10-15|15:20|16:30
        SES-091|North Gym|2026-10-16|09:10|09:35
        SES-092|Union Hall|2026-10-17|10:30|11:00
        SES-093|Arts Loft|2026-10-18|11:30|12:05
        SES-094|Maple Library|2026-10-19|12:50|13:30
        SES-095|Field House|2026-10-20|14:10|14:55
        SES-096|Design Lab|2026-10-21|15:30|16:20
        SES-097|South Court|2026-10-22|09:00|09:55
        SES-098|Orchard Annex|2026-10-23|10:20|11:20
        SES-099|Hillside Center|2026-10-24|11:40|12:45
        SES-100|Cedar Studio|2026-10-25|13:00|14:10
        SES-101|Science East|2026-11-01|14:00|14:25
        SES-102|North Gym|2026-11-02|15:20|15:50
        SES-103|Union Hall|2026-11-03|09:10|09:45
        SES-104|Arts Loft|2026-11-04|10:30|11:10
        SES-105|Maple Library|2026-11-05|11:30|12:15
        SES-106|Field House|2026-11-06|12:50|13:40
        SES-107|Design Lab|2026-11-07|14:10|15:05
        SES-108|South Court|2026-11-08|15:30|16:30
        SES-109|Orchard Annex|2026-11-09|09:00|10:05
        SES-110|Hillside Center|2026-11-10|10:20|11:30
        SES-111|Cedar Studio|2026-11-11|11:40|12:05
        SES-112|Science East|2026-11-12|13:00|13:30
        SES-113|North Gym|2026-11-13|14:00|14:35
        SES-114|Union Hall|2026-11-14|15:20|16:00
        SES-115|Arts Loft|2026-11-15|09:10|09:55
        SES-116|Maple Library|2026-11-16|10:30|11:20
        SES-117|Field House|2026-11-17|11:30|12:25
        SES-118|Design Lab|2026-11-18|12:50|13:50
        SES-119|South Court|2026-11-19|14:10|15:15
        SES-120|Orchard Annex|2026-11-20|15:30|16:40
        SES-121|Hillside Center|2026-11-21|09:00|09:25
        SES-122|Cedar Studio|2026-11-22|10:20|10:50
        SES-123|Science East|2026-11-23|11:40|12:15
        SES-124|North Gym|2026-11-24|13:00|13:40
        SES-125|Union Hall|2026-11-25|14:00|14:45
        SES-126|Arts Loft|2026-11-01|15:20|16:10
        SES-127|Maple Library|2026-11-02|09:10|10:05
        SES-128|Field House|2026-11-03|10:30|11:30
        SES-129|Design Lab|2026-11-04|11:30|12:35
        SES-130|South Court|2026-11-05|12:50|14:00
        SES-131|Orchard Annex|2026-11-06|14:10|14:35
        SES-132|Hillside Center|2026-11-07|15:30|16:00
        SES-133|Cedar Studio|2026-11-08|09:00|09:35
        SES-134|Science East|2026-11-09|10:20|11:00
        SES-135|North Gym|2026-11-10|11:40|12:25
        SES-136|Union Hall|2026-11-11|13:00|13:50
        SES-137|Arts Loft|2026-11-12|14:00|14:55
        SES-138|Maple Library|2026-11-13|15:20|16:20
        SES-139|Field House|2026-11-14|09:10|10:15
        SES-140|Design Lab|2026-11-15|10:30|11:40
        SES-141|South Court|2026-11-16|11:30|11:55
        SES-142|Orchard Annex|2026-11-17|12:50|13:20
        SES-143|Hillside Center|2026-11-18|14:10|14:45
        SES-144|Cedar Studio|2026-11-19|15:30|16:10
        SES-145|Science East|2026-11-20|09:00|09:45
        """;
    private static final Map<String, Session> SESSIONS = loadSessions();

    private DeskHours() {
    }

    public static Optional<Session> findSession(String code) {
        return Optional.ofNullable(SESSIONS.get(code));
    }

    public static Optional<String> readEventNote(String code) {
        return ServiceCalendar.readCalendarNote(code);
    }

    private static Map<String, Session> loadSessions() {
        Map<String, Session> sessions = new HashMap<>();
        SHIFTS.lines().forEach(row -> {
            String[] columns = row.split("\\|", -1);
            Session session = new Session(columns[0], columns[1], LocalDate.parse(columns[2]),
                    LocalTime.parse(columns[3]), LocalTime.parse(columns[4]));
            if (sessions.putIfAbsent(session.code(), session) != null) {
                throw new IllegalStateException("Duplicate session: " + session.code());
            }
        });
        return Map.copyOf(sessions);
    }
}
