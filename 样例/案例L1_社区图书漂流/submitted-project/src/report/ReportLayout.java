package report;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Print layouts by display surface and collection. */
public final class ReportLayout {
    private static final String DIRECTORY = """
        FMT-001|desk card / Local History / Maple Court; show the reader, loan count and most recent date.
        FMT-002|branch board / Short Fiction / River Gate; show the reader, loan count and most recent date.
        FMT-003|pickup slip / Maker Corner / Linden Market; show the reader, loan count and most recent date.
        FMT-004|volunteer folder / Poetry Circle / Canal Steps; show the reader, loan count and most recent date.
        FMT-005|return receipt / Short Fiction / River Gate; show the reader, loan count and most recent date.
        FMT-006|desk card / Maker Corner / Linden Market; show the reader, loan count and most recent date.
        FMT-007|branch board / Poetry Circle / Canal Steps; show the reader, loan count and most recent date.
        FMT-008|pickup slip / Short Fiction / River Gate; show the reader, loan count and most recent date.
        FMT-009|volunteer folder / Young Readers / Linden Market; show the reader, loan count and most recent date.
        FMT-010|return receipt / Poetry Circle / Canal Steps; show the reader, loan count and most recent date.
        FMT-011|desk card / Short Fiction / River Gate; show the reader, loan count and most recent date.
        FMT-012|branch board / Young Readers / Linden Market; show the reader, loan count and most recent date.
        FMT-013|pickup slip / Poetry Circle / Canal Steps; show the reader, loan count and most recent date.
        FMT-014|volunteer folder / City Guides / River Gate; show the reader, loan count and most recent date.
        FMT-015|return receipt / Young Readers / Linden Market; show the reader, loan count and most recent date.
        FMT-016|desk card / Poetry Circle / Canal Steps; show the reader, loan count and most recent date.
        FMT-017|branch board / City Guides / River Gate; show the reader, loan count and most recent date.
        FMT-018|pickup slip / Young Readers / Linden Market; show the reader, loan count and most recent date.
        FMT-019|volunteer folder / Field Reference / Canal Steps; show the reader, loan count and most recent date.
        FMT-020|return receipt / City Guides / River Gate; show the reader, loan count and most recent date.
        FMT-021|desk card / Young Readers / Linden Market; show the reader, loan count and most recent date.
        FMT-022|branch board / Field Reference / Canal Steps; show the reader, loan count and most recent date.
        FMT-023|pickup slip / City Guides / River Gate; show the reader, loan count and most recent date.
        FMT-024|volunteer folder / Nature Notes / Linden Market; show the reader, loan count and most recent date.
        FMT-025|return receipt / Field Reference / Canal Steps; show the reader, loan count and most recent date.
        FMT-026|desk card / City Guides / River Gate; show the reader, loan count and most recent date.
        FMT-027|branch board / Nature Notes / Linden Market; show the reader, loan count and most recent date.
        FMT-028|pickup slip / Field Reference / Canal Steps; show the reader, loan count and most recent date.
        FMT-029|volunteer folder / Family Reading / River Gate; show the reader, loan count and most recent date.
        FMT-030|return receipt / Nature Notes / Linden Market; show the reader, loan count and most recent date.
        FMT-031|desk card / Field Reference / Canal Steps; show the reader, loan count and most recent date.
        FMT-032|branch board / Family Reading / River Gate; show the reader, loan count and most recent date.
        FMT-033|pickup slip / Nature Notes / Linden Market; show the reader, loan count and most recent date.
        FMT-034|volunteer folder / Memoir / Canal Steps; show the reader, loan count and most recent date.
        FMT-035|return receipt / Family Reading / River Gate; show the reader, loan count and most recent date.
        FMT-036|desk card / Nature Notes / Linden Market; show the reader, loan count and most recent date.
        FMT-037|branch board / Memoir / Canal Steps; show the reader, loan count and most recent date.
        FMT-038|pickup slip / Family Reading / River Gate; show the reader, loan count and most recent date.
        FMT-039|volunteer folder / Local History / Linden Market; show the reader, loan count and most recent date.
        FMT-040|return receipt / Memoir / Canal Steps; show the reader, loan count and most recent date.
        FMT-041|desk card / Family Reading / River Gate; show the reader, loan count and most recent date.
        FMT-042|branch board / Local History / Linden Market; show the reader, loan count and most recent date.
        FMT-043|pickup slip / Memoir / Canal Steps; show the reader, loan count and most recent date.
        FMT-044|volunteer folder / Maker Corner / River Gate; show the reader, loan count and most recent date.
        FMT-045|return receipt / Local History / Linden Market; show the reader, loan count and most recent date.
        FMT-046|desk card / Memoir / Canal Steps; show the reader, loan count and most recent date.
        FMT-047|branch board / Maker Corner / River Gate; show the reader, loan count and most recent date.
        FMT-048|pickup slip / Local History / Linden Market; show the reader, loan count and most recent date.
        FMT-049|volunteer folder / Short Fiction / Canal Steps; show the reader, loan count and most recent date.
        FMT-050|return receipt / Maker Corner / River Gate; show the reader, loan count and most recent date.
        FMT-051|desk card / Local History / Linden Market; show the reader, loan count and most recent date.
        FMT-052|branch board / Short Fiction / Canal Steps; show the reader, loan count and most recent date.
        FMT-053|pickup slip / Maker Corner / River Gate; show the reader, loan count and most recent date.
        FMT-054|volunteer folder / Poetry Circle / Cedar Walk; show the reader, loan count and most recent date.
        FMT-055|return receipt / Short Fiction / Canal Steps; show the reader, loan count and most recent date.
        FMT-056|desk card / Maker Corner / River Gate; show the reader, loan count and most recent date.
        FMT-057|branch board / Poetry Circle / Cedar Walk; show the reader, loan count and most recent date.
        FMT-058|pickup slip / Short Fiction / Canal Steps; show the reader, loan count and most recent date.
        FMT-059|volunteer folder / Young Readers / River Gate; show the reader, loan count and most recent date.
        FMT-060|return receipt / Poetry Circle / Cedar Walk; show the reader, loan count and most recent date.
        FMT-061|desk card / Short Fiction / Canal Steps; show the reader, loan count and most recent date.
        FMT-062|branch board / Young Readers / River Gate; show the reader, loan count and most recent date.
        FMT-063|pickup slip / Poetry Circle / Cedar Walk; show the reader, loan count and most recent date.
        FMT-064|volunteer folder / City Guides / Canal Steps; show the reader, loan count and most recent date.
        FMT-065|return receipt / Young Readers / River Gate; show the reader, loan count and most recent date.
        FMT-066|desk card / Poetry Circle / Cedar Walk; show the reader, loan count and most recent date.
        FMT-067|branch board / City Guides / Canal Steps; show the reader, loan count and most recent date.
        FMT-068|pickup slip / Young Readers / River Gate; show the reader, loan count and most recent date.
        FMT-069|volunteer folder / Field Reference / Cedar Walk; show the reader, loan count and most recent date.
        FMT-070|return receipt / City Guides / Canal Steps; show the reader, loan count and most recent date.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ReportLayout() {
    }

    public static Optional<String> lookupReportLayout(String code) {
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
