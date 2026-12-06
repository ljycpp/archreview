package checkout;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Equipment return and intake locations. */
public final class ReturnStations {
    private static final String DIRECTORY = """
        RET-001|Cedar Studio / blue counter: return Tripod kit in its case and allow time for a condition check.
        RET-002|Science East / setup bench: return Audio recorder in its case and allow time for a condition check.
        RET-003|North Gym / sign-in table: return Lighting stand in its case and allow time for a condition check.
        RET-004|Union Hall / blue counter: return Tripod kit in its case and allow time for a condition check.
        RET-005|Arts Loft / setup bench: return Audio recorder in its case and allow time for a condition check.
        RET-006|Maple Library / sign-in table: return Lighting stand in its case and allow time for a condition check.
        RET-007|Field House / blue counter: return Tripod kit in its case and allow time for a condition check.
        RET-008|Design Lab / setup bench: return Audio recorder in its case and allow time for a condition check.
        RET-009|South Court / sign-in table: return Lighting stand in its case and allow time for a condition check.
        RET-010|Orchard Annex / blue counter: return Tripod kit in its case and allow time for a condition check.
        RET-011|Hillside Center / setup bench: return Audio recorder in its case and allow time for a condition check.
        RET-012|Cedar Studio / side reception: return Lighting stand in its case and allow time for a condition check.
        RET-013|Science East / equipment cage: return Tripod kit in its case and allow time for a condition check.
        RET-014|North Gym / store room: return Audio recorder in its case and allow time for a condition check.
        RET-015|Union Hall / side reception: return Lighting stand in its case and allow time for a condition check.
        RET-016|Arts Loft / equipment cage: return Tripod kit in its case and allow time for a condition check.
        RET-017|Maple Library / store room: return Audio recorder in its case and allow time for a condition check.
        RET-018|Field House / side reception: return Lighting stand in its case and allow time for a condition check.
        RET-019|Design Lab / equipment cage: return Tripod kit in its case and allow time for a condition check.
        RET-020|South Court / store room: return Audio recorder in its case and allow time for a condition check.
        RET-021|Orchard Annex / side reception: return Lighting stand in its case and allow time for a condition check.
        RET-022|Hillside Center / equipment cage: return Tripod kit in its case and allow time for a condition check.
        RET-023|Cedar Studio / front office: return Audio recorder in its case and allow time for a condition check.
        RET-024|Science East / pickup locker: return Lighting stand in its case and allow time for a condition check.
        RET-025|North Gym / returns trolley: return Tripod kit in its case and allow time for a condition check.
        RET-026|Union Hall / front office: return Audio recorder in its case and allow time for a condition check.
        RET-027|Arts Loft / pickup locker: return Lighting stand in its case and allow time for a condition check.
        RET-028|Maple Library / returns trolley: return Tripod kit in its case and allow time for a condition check.
        RET-029|Field House / front office: return Audio recorder in its case and allow time for a condition check.
        RET-030|Design Lab / pickup locker: return Lighting stand in its case and allow time for a condition check.
        RET-031|South Court / returns trolley: return Tripod kit in its case and allow time for a condition check.
        RET-032|Orchard Annex / front office: return Audio recorder in its case and allow time for a condition check.
        RET-033|Hillside Center / pickup locker: return Lighting stand in its case and allow time for a condition check.
        RET-034|Cedar Studio / sign-in table: return Tripod kit in its case and allow time for a condition check.
        RET-035|Science East / blue counter: return Cable case in its case and allow time for a condition check.
        RET-036|North Gym / setup bench: return Lighting stand in its case and allow time for a condition check.
        RET-037|Union Hall / sign-in table: return Tripod kit in its case and allow time for a condition check.
        RET-038|Arts Loft / blue counter: return Cable case in its case and allow time for a condition check.
        RET-039|Maple Library / setup bench: return Lighting stand in its case and allow time for a condition check.
        RET-040|Field House / sign-in table: return Tripod kit in its case and allow time for a condition check.
        RET-041|Design Lab / blue counter: return Cable case in its case and allow time for a condition check.
        RET-042|South Court / setup bench: return Lighting stand in its case and allow time for a condition check.
        RET-043|Orchard Annex / sign-in table: return Tripod kit in its case and allow time for a condition check.
        RET-044|Hillside Center / blue counter: return Cable case in its case and allow time for a condition check.
        RET-045|Cedar Studio / store room: return Lighting stand in its case and allow time for a condition check.
        RET-046|Science East / side reception: return Tripod kit in its case and allow time for a condition check.
        RET-047|North Gym / equipment cage: return Cable case in its case and allow time for a condition check.
        RET-048|Union Hall / store room: return Lighting stand in its case and allow time for a condition check.
        RET-049|Arts Loft / side reception: return Tripod kit in its case and allow time for a condition check.
        RET-050|Maple Library / equipment cage: return Cable case in its case and allow time for a condition check.
        RET-051|Field House / store room: return Lighting stand in its case and allow time for a condition check.
        RET-052|Design Lab / side reception: return Tripod kit in its case and allow time for a condition check.
        RET-053|South Court / equipment cage: return Cable case in its case and allow time for a condition check.
        RET-054|Orchard Annex / store room: return Lighting stand in its case and allow time for a condition check.
        RET-055|Hillside Center / side reception: return Tripod kit in its case and allow time for a condition check.
        RET-056|Cedar Studio / returns trolley: return Cable case in its case and allow time for a condition check.
        RET-057|Science East / front office: return Lighting stand in its case and allow time for a condition check.
        RET-058|North Gym / pickup locker: return Tripod kit in its case and allow time for a condition check.
        RET-059|Union Hall / returns trolley: return Cable case in its case and allow time for a condition check.
        RET-060|Arts Loft / front office: return Lighting stand in its case and allow time for a condition check.
        RET-061|Maple Library / pickup locker: return Tripod kit in its case and allow time for a condition check.
        RET-062|Field House / returns trolley: return Cable case in its case and allow time for a condition check.
        RET-063|Design Lab / front office: return Lighting stand in its case and allow time for a condition check.
        RET-064|South Court / pickup locker: return Tripod kit in its case and allow time for a condition check.
        RET-065|Orchard Annex / returns trolley: return Cable case in its case and allow time for a condition check.
        RET-066|Hillside Center / front office: return Lighting stand in its case and allow time for a condition check.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ReturnStations() {
    }

    public static Optional<String> findReturnStation(String code) {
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
