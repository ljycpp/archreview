package notice;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Print-ready wording for circulation notices. */
public final class NoticeTemplate {
    private static final String DIRECTORY = """
        TXT-001|Maple Court: Local History circulation slips will be ready at the public desk on Monday.
        TXT-002|Pine Square: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-003|East Terrace: Short Fiction circulation slips will be ready at the public desk on Friday.
        TXT-004|Willow Lane: Local History circulation slips will be ready at the public desk on Monday.
        TXT-005|Alder Hall: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-006|Elm House: Short Fiction circulation slips will be ready at the public desk on Friday.
        TXT-007|West Arcade: Local History circulation slips will be ready at the public desk on Monday.
        TXT-008|Cedar Walk: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-009|Canal Steps: Short Fiction circulation slips will be ready at the public desk on Friday.
        TXT-010|River Gate: Local History circulation slips will be ready at the public desk on Monday.
        TXT-011|Linden Market: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-012|Maple Court: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-013|Pine Square: Local History circulation slips will be ready at the public desk on Monday.
        TXT-014|East Terrace: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-015|Willow Lane: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-016|Alder Hall: Local History circulation slips will be ready at the public desk on Monday.
        TXT-017|Elm House: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-018|West Arcade: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-019|Cedar Walk: Local History circulation slips will be ready at the public desk on Monday.
        TXT-020|Canal Steps: Maker Corner circulation slips will be ready at the public desk on Wednesday.
        TXT-021|River Gate: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-022|Linden Market: Local History circulation slips will be ready at the public desk on Monday.
        TXT-023|Maple Court: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-024|Pine Square: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-025|East Terrace: Local History circulation slips will be ready at the public desk on Monday.
        TXT-026|Willow Lane: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-027|Alder Hall: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-028|Elm House: Local History circulation slips will be ready at the public desk on Monday.
        TXT-029|West Arcade: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-030|Cedar Walk: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-031|Canal Steps: Local History circulation slips will be ready at the public desk on Monday.
        TXT-032|River Gate: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-033|Linden Market: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-034|Maple Court: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-035|Pine Square: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-036|East Terrace: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-037|Willow Lane: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-038|Alder Hall: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-039|Elm House: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-040|West Arcade: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-041|Cedar Walk: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-042|Canal Steps: Memoir circulation slips will be ready at the public desk on Friday.
        TXT-043|River Gate: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-044|Linden Market: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-045|Maple Court: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-046|Pine Square: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-047|East Terrace: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-048|Willow Lane: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-049|Alder Hall: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-050|Elm House: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-051|West Arcade: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-052|Cedar Walk: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-053|Canal Steps: Family Reading circulation slips will be ready at the public desk on Wednesday.
        TXT-054|River Gate: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-055|Linden Market: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-056|Maple Court: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-057|Pine Square: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-058|East Terrace: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-059|Willow Lane: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-060|Alder Hall: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-061|Elm House: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-062|West Arcade: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-063|Cedar Walk: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-064|Canal Steps: Nature Notes circulation slips will be ready at the public desk on Monday.
        TXT-065|River Gate: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-066|Linden Market: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-067|Maple Court: Young Readers circulation slips will be ready at the public desk on Monday.
        TXT-068|Pine Square: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-069|East Terrace: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-070|Willow Lane: Young Readers circulation slips will be ready at the public desk on Monday.
        TXT-071|Alder Hall: City Guides circulation slips will be ready at the public desk on Wednesday.
        TXT-072|Elm House: Field Reference circulation slips will be ready at the public desk on Friday.
        TXT-073|West Arcade: Young Readers circulation slips will be ready at the public desk on Monday.
        """;
    private static final Map<String, String> BY_CODE = load();

    private NoticeTemplate() {
    }

    public static Optional<String> lookupNoticeWording(String code) {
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
