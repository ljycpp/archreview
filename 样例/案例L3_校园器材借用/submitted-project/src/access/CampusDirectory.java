package access;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Campus service desk locations. */
public final class CampusDirectory {
    private static final String DIRECTORY = """
        LOC-001|Cedar Studio at the blue counter; counter access is shared with course groups.
        LOC-002|Science East at the sign-in table; counter access is shared with workshop staff.
        LOC-003|North Gym at the setup bench; counter access is shared with event stewards.
        LOC-004|Union Hall at the blue counter; counter access is shared with course groups.
        LOC-005|Arts Loft at the sign-in table; counter access is shared with workshop staff.
        LOC-006|Maple Library at the setup bench; counter access is shared with event stewards.
        LOC-007|Field House at the blue counter; counter access is shared with course groups.
        LOC-008|Design Lab at the sign-in table; counter access is shared with workshop staff.
        LOC-009|South Court at the setup bench; counter access is shared with event stewards.
        LOC-010|Orchard Annex at the blue counter; counter access is shared with course groups.
        LOC-011|Hillside Center at the sign-in table; counter access is shared with workshop staff.
        LOC-012|Cedar Studio at the store room; counter access is shared with event stewards.
        LOC-013|Science East at the equipment cage; counter access is shared with course groups.
        LOC-014|North Gym at the side reception; counter access is shared with workshop staff.
        LOC-015|Union Hall at the store room; counter access is shared with event stewards.
        LOC-016|Arts Loft at the equipment cage; counter access is shared with course groups.
        LOC-017|Maple Library at the side reception; counter access is shared with workshop staff.
        LOC-018|Field House at the store room; counter access is shared with event stewards.
        LOC-019|Design Lab at the equipment cage; counter access is shared with course groups.
        LOC-020|South Court at the side reception; counter access is shared with workshop staff.
        LOC-021|Orchard Annex at the store room; counter access is shared with event stewards.
        LOC-022|Hillside Center at the equipment cage; counter access is shared with course groups.
        LOC-023|Cedar Studio at the pickup locker; counter access is shared with workshop staff.
        LOC-024|Science East at the front office; counter access is shared with event stewards.
        LOC-025|North Gym at the returns trolley; counter access is shared with course groups.
        LOC-026|Union Hall at the pickup locker; counter access is shared with workshop staff.
        LOC-027|Arts Loft at the front office; counter access is shared with event stewards.
        LOC-028|Maple Library at the returns trolley; counter access is shared with course groups.
        LOC-029|Field House at the pickup locker; counter access is shared with workshop staff.
        LOC-030|Design Lab at the front office; counter access is shared with event stewards.
        LOC-031|South Court at the returns trolley; counter access is shared with course groups.
        LOC-032|Orchard Annex at the pickup locker; counter access is shared with workshop staff.
        LOC-033|Hillside Center at the front office; counter access is shared with event stewards.
        LOC-034|Cedar Studio at the sign-in table; counter access is shared with course groups.
        LOC-035|Science East at the setup bench; counter access is shared with workshop staff.
        LOC-036|North Gym at the blue counter; counter access is shared with coaching staff.
        LOC-037|Union Hall at the sign-in table; counter access is shared with course groups.
        LOC-038|Arts Loft at the setup bench; counter access is shared with workshop staff.
        LOC-039|Maple Library at the blue counter; counter access is shared with coaching staff.
        LOC-040|Field House at the sign-in table; counter access is shared with course groups.
        LOC-041|Design Lab at the setup bench; counter access is shared with workshop staff.
        LOC-042|South Court at the blue counter; counter access is shared with coaching staff.
        LOC-043|Orchard Annex at the sign-in table; counter access is shared with course groups.
        LOC-044|Hillside Center at the setup bench; counter access is shared with workshop staff.
        LOC-045|Cedar Studio at the equipment cage; counter access is shared with coaching staff.
        LOC-046|Science East at the side reception; counter access is shared with course groups.
        LOC-047|North Gym at the store room; counter access is shared with workshop staff.
        LOC-048|Union Hall at the equipment cage; counter access is shared with coaching staff.
        LOC-049|Arts Loft at the side reception; counter access is shared with course groups.
        LOC-050|Maple Library at the store room; counter access is shared with workshop staff.
        LOC-051|Field House at the equipment cage; counter access is shared with coaching staff.
        LOC-052|Design Lab at the side reception; counter access is shared with course groups.
        LOC-053|South Court at the store room; counter access is shared with workshop staff.
        LOC-054|Orchard Annex at the equipment cage; counter access is shared with coaching staff.
        LOC-055|Hillside Center at the side reception; counter access is shared with course groups.
        LOC-056|Cedar Studio at the front office; counter access is shared with workshop staff.
        LOC-057|Science East at the returns trolley; counter access is shared with coaching staff.
        LOC-058|North Gym at the pickup locker; counter access is shared with course groups.
        LOC-059|Union Hall at the front office; counter access is shared with workshop staff.
        LOC-060|Arts Loft at the returns trolley; counter access is shared with coaching staff.
        LOC-061|Maple Library at the pickup locker; counter access is shared with course groups.
        LOC-062|Field House at the front office; counter access is shared with workshop staff.
        LOC-063|Design Lab at the returns trolley; counter access is shared with coaching staff.
        LOC-064|South Court at the pickup locker; counter access is shared with course groups.
        LOC-065|Orchard Annex at the front office; counter access is shared with workshop staff.
        LOC-066|Hillside Center at the returns trolley; counter access is shared with coaching staff.
        LOC-067|Cedar Studio at the setup bench; counter access is shared with course groups.
        LOC-068|Science East at the blue counter; counter access is shared with orientation groups.
        LOC-069|North Gym at the sign-in table; counter access is shared with coaching staff.
        LOC-070|Union Hall at the setup bench; counter access is shared with course groups.
        LOC-071|Arts Loft at the blue counter; counter access is shared with orientation groups.
        LOC-072|Maple Library at the sign-in table; counter access is shared with coaching staff.
        LOC-073|Field House at the setup bench; counter access is shared with course groups.
        LOC-074|Design Lab at the blue counter; counter access is shared with orientation groups.
        LOC-075|South Court at the sign-in table; counter access is shared with coaching staff.
        LOC-076|Orchard Annex at the setup bench; counter access is shared with course groups.
        LOC-077|Hillside Center at the blue counter; counter access is shared with orientation groups.
        LOC-078|Cedar Studio at the side reception; counter access is shared with coaching staff.
        LOC-079|Science East at the store room; counter access is shared with course groups.
        LOC-080|North Gym at the equipment cage; counter access is shared with orientation groups.
        """;
    private static final Map<String, String> BY_CODE = load();

    private CampusDirectory() {
    }

    public static Optional<String> findServiceDesk(String code) {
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
