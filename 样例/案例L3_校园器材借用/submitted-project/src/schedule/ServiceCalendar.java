package schedule;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Service calendar notes for campus events. */
public final class ServiceCalendar {
    private static final String DIRECTORY = """
        CAL-001|orientation week at Cedar Studio: check the posted shift list before sending course groups to the counter.
        CAL-002|assessment week at Union Hall: check the posted shift list before sending workshop staff to the counter.
        CAL-003|project week at Design Lab: check the posted shift list before sending event stewards to the counter.
        CAL-004|summer briefing at Hillside Center: check the posted shift list before sending studio monitors to the counter.
        CAL-005|midterm period at Union Hall: check the posted shift list before sending workshop staff to the counter.
        CAL-006|arrival weekend at Field House: check the posted shift list before sending event stewards to the counter.
        CAL-007|reading week at Hillside Center: check the posted shift list before sending studio monitors to the counter.
        CAL-008|orientation week at Union Hall: check the posted shift list before sending workshop staff to the counter.
        CAL-009|assessment week at Field House: check the posted shift list before sending event stewards to the counter.
        CAL-010|project week at Hillside Center: check the posted shift list before sending studio monitors to the counter.
        CAL-011|summer briefing at North Gym: check the posted shift list before sending workshop staff to the counter.
        CAL-012|midterm period at Field House: check the posted shift list before sending event stewards to the counter.
        CAL-013|arrival weekend at Orchard Annex: check the posted shift list before sending studio monitors to the counter.
        CAL-014|reading week at North Gym: check the posted shift list before sending workshop staff to the counter.
        CAL-015|orientation week at Field House: check the posted shift list before sending event stewards to the counter.
        CAL-016|assessment week at Orchard Annex: check the posted shift list before sending studio monitors to the counter.
        CAL-017|project week at North Gym: check the posted shift list before sending workshop staff to the counter.
        CAL-018|summer briefing at Maple Library: check the posted shift list before sending event stewards to the counter.
        CAL-019|midterm period at Orchard Annex: check the posted shift list before sending studio monitors to the counter.
        CAL-020|arrival weekend at Science East: check the posted shift list before sending workshop staff to the counter.
        CAL-021|reading week at Maple Library: check the posted shift list before sending event stewards to the counter.
        CAL-022|orientation week at Orchard Annex: check the posted shift list before sending studio monitors to the counter.
        CAL-023|assessment week at Science East: check the posted shift list before sending workshop staff to the counter.
        CAL-024|project week at Maple Library: check the posted shift list before sending event stewards to the counter.
        CAL-025|summer briefing at South Court: check the posted shift list before sending studio monitors to the counter.
        CAL-026|midterm period at Science East: check the posted shift list before sending workshop staff to the counter.
        CAL-027|arrival weekend at Arts Loft: check the posted shift list before sending event stewards to the counter.
        CAL-028|reading week at South Court: check the posted shift list before sending studio monitors to the counter.
        CAL-029|orientation week at Science East: check the posted shift list before sending workshop staff to the counter.
        CAL-030|assessment week at Arts Loft: check the posted shift list before sending event stewards to the counter.
        CAL-031|project week at South Court: check the posted shift list before sending studio monitors to the counter.
        CAL-032|summer briefing at Cedar Studio: check the posted shift list before sending workshop staff to the counter.
        CAL-033|midterm period at Arts Loft: check the posted shift list before sending event stewards to the counter.
        CAL-034|arrival weekend at Design Lab: check the posted shift list before sending studio monitors to the counter.
        CAL-035|reading week at Cedar Studio: check the posted shift list before sending workshop staff to the counter.
        CAL-036|orientation week at Arts Loft: check the posted shift list before sending event stewards to the counter.
        CAL-037|assessment week at Design Lab: check the posted shift list before sending studio monitors to the counter.
        CAL-038|project week at Cedar Studio: check the posted shift list before sending workshop staff to the counter.
        CAL-039|summer briefing at Union Hall: check the posted shift list before sending event stewards to the counter.
        CAL-040|midterm period at Design Lab: check the posted shift list before sending studio monitors to the counter.
        CAL-041|arrival weekend at Hillside Center: check the posted shift list before sending society teams to the counter.
        CAL-042|reading week at Union Hall: check the posted shift list before sending event stewards to the counter.
        CAL-043|orientation week at Design Lab: check the posted shift list before sending studio monitors to the counter.
        CAL-044|assessment week at Hillside Center: check the posted shift list before sending society teams to the counter.
        CAL-045|project week at Union Hall: check the posted shift list before sending event stewards to the counter.
        CAL-046|summer briefing at Field House: check the posted shift list before sending studio monitors to the counter.
        CAL-047|midterm period at Hillside Center: check the posted shift list before sending society teams to the counter.
        CAL-048|arrival weekend at North Gym: check the posted shift list before sending event stewards to the counter.
        CAL-049|reading week at Field House: check the posted shift list before sending studio monitors to the counter.
        CAL-050|orientation week at Hillside Center: check the posted shift list before sending society teams to the counter.
        CAL-051|assessment week at North Gym: check the posted shift list before sending event stewards to the counter.
        CAL-052|project week at Field House: check the posted shift list before sending studio monitors to the counter.
        CAL-053|summer briefing at Orchard Annex: check the posted shift list before sending society teams to the counter.
        CAL-054|midterm period at North Gym: check the posted shift list before sending event stewards to the counter.
        CAL-055|arrival weekend at Maple Library: check the posted shift list before sending studio monitors to the counter.
        CAL-056|reading week at Orchard Annex: check the posted shift list before sending society teams to the counter.
        CAL-057|orientation week at North Gym: check the posted shift list before sending event stewards to the counter.
        CAL-058|assessment week at Maple Library: check the posted shift list before sending studio monitors to the counter.
        CAL-059|project week at Orchard Annex: check the posted shift list before sending society teams to the counter.
        CAL-060|summer briefing at Science East: check the posted shift list before sending event stewards to the counter.
        CAL-061|midterm period at Maple Library: check the posted shift list before sending studio monitors to the counter.
        CAL-062|arrival weekend at South Court: check the posted shift list before sending society teams to the counter.
        CAL-063|reading week at Science East: check the posted shift list before sending event stewards to the counter.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ServiceCalendar() {
    }

    public static Optional<String> readCalendarNote(String code) {
        return Optional.ofNullable(BY_CODE.get(code));
    }

    private static Map<String, String> load() {
        Map<String, String> entries = new LinkedHashMap<>();
        for (String line : DIRECTORY.lines().toList()) {
            int separator = line.indexOf('|');
            String code = line.substring(0, separator);
            String description = line.substring(separator + 1);
            if (entries.putIfAbsent(code, description) != null) {
                throw new IllegalStateException("Duplicate directory code: " + code);
            }
        }
        return Map.copyOf(entries);
    }
}
