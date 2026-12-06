package loan;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Branch routes for locating retained circulation sheets. */
public final class LoanArchive {
    private static final String DIRECTORY = """
        ARC-001|Maple Court / Local History; open the circulation binder using the desk card reference.
        ARC-002|Linden Market / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-003|River Gate / Maker Corner; open the circulation binder using the branch board reference.
        ARC-004|Canal Steps / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-005|Cedar Walk / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-006|West Arcade / Maker Corner; open the circulation binder using the branch board reference.
        ARC-007|Elm House / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-008|Alder Hall / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-009|Willow Lane / Maker Corner; open the circulation binder using the branch board reference.
        ARC-010|East Terrace / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-011|Pine Square / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-012|Maple Court / Maker Corner; open the circulation binder using the branch board reference.
        ARC-013|Linden Market / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-014|River Gate / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-015|Canal Steps / Young Readers; open the circulation binder using the branch board reference.
        ARC-016|Cedar Walk / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-017|West Arcade / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-018|Elm House / Young Readers; open the circulation binder using the branch board reference.
        ARC-019|Alder Hall / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-020|Willow Lane / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-021|East Terrace / Young Readers; open the circulation binder using the branch board reference.
        ARC-022|Pine Square / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-023|Maple Court / Short Fiction; open the circulation binder using the pickup slip reference.
        ARC-024|Linden Market / Young Readers; open the circulation binder using the branch board reference.
        ARC-025|River Gate / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-026|Canal Steps / City Guides; open the circulation binder using the pickup slip reference.
        ARC-027|Cedar Walk / Young Readers; open the circulation binder using the branch board reference.
        ARC-028|West Arcade / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-029|Elm House / City Guides; open the circulation binder using the pickup slip reference.
        ARC-030|Alder Hall / Young Readers; open the circulation binder using the branch board reference.
        ARC-031|Willow Lane / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-032|East Terrace / City Guides; open the circulation binder using the pickup slip reference.
        ARC-033|Pine Square / Young Readers; open the circulation binder using the branch board reference.
        ARC-034|Maple Court / Poetry Circle; open the circulation binder using the volunteer folder reference.
        ARC-035|Linden Market / City Guides; open the circulation binder using the pickup slip reference.
        ARC-036|River Gate / Young Readers; open the circulation binder using the branch board reference.
        ARC-037|Canal Steps / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-038|Cedar Walk / City Guides; open the circulation binder using the pickup slip reference.
        ARC-039|West Arcade / Young Readers; open the circulation binder using the branch board reference.
        ARC-040|Elm House / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-041|Alder Hall / City Guides; open the circulation binder using the pickup slip reference.
        ARC-042|Willow Lane / Young Readers; open the circulation binder using the branch board reference.
        ARC-043|East Terrace / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-044|Pine Square / City Guides; open the circulation binder using the pickup slip reference.
        ARC-045|Maple Court / Young Readers; open the circulation binder using the branch board reference.
        ARC-046|Linden Market / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-047|River Gate / City Guides; open the circulation binder using the pickup slip reference.
        ARC-048|Canal Steps / Nature Notes; open the circulation binder using the branch board reference.
        ARC-049|Cedar Walk / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-050|West Arcade / City Guides; open the circulation binder using the pickup slip reference.
        ARC-051|Elm House / Nature Notes; open the circulation binder using the branch board reference.
        ARC-052|Alder Hall / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-053|Willow Lane / City Guides; open the circulation binder using the pickup slip reference.
        ARC-054|East Terrace / Nature Notes; open the circulation binder using the branch board reference.
        ARC-055|Pine Square / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-056|Maple Court / City Guides; open the circulation binder using the pickup slip reference.
        ARC-057|Linden Market / Nature Notes; open the circulation binder using the branch board reference.
        ARC-058|River Gate / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-059|Canal Steps / Family Reading; open the circulation binder using the pickup slip reference.
        ARC-060|Cedar Walk / Nature Notes; open the circulation binder using the branch board reference.
        ARC-061|West Arcade / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-062|Elm House / Family Reading; open the circulation binder using the pickup slip reference.
        ARC-063|Alder Hall / Nature Notes; open the circulation binder using the branch board reference.
        ARC-064|Willow Lane / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-065|East Terrace / Family Reading; open the circulation binder using the pickup slip reference.
        ARC-066|Pine Square / Nature Notes; open the circulation binder using the branch board reference.
        ARC-067|Maple Court / Field Reference; open the circulation binder using the volunteer folder reference.
        ARC-068|Linden Market / Family Reading; open the circulation binder using the pickup slip reference.
        ARC-069|River Gate / Nature Notes; open the circulation binder using the branch board reference.
        ARC-070|Canal Steps / Memoir; open the circulation binder using the volunteer folder reference.
        ARC-071|Cedar Walk / Family Reading; open the circulation binder using the pickup slip reference.
        """;
    private static final Map<String, String> BY_CODE = load();

    private LoanArchive() {
    }

    public static Optional<String> findArchiveGuide(String code) {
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
