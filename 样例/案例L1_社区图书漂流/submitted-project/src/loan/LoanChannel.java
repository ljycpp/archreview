package loan;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Channels for circulating branch paperwork. */
public final class LoanChannel {
    private static final String DIRECTORY = """
        CH-001|desk card at Maple Court; circulation materials checked by the shift lead each Monday.
        CH-002|branch board at River Gate; circulation materials checked by the shift lead each Wednesday.
        CH-003|pickup slip at Linden Market; circulation materials checked by the shift lead each Friday.
        CH-004|volunteer folder at Canal Steps; circulation materials checked by the shift lead each Sunday.
        CH-005|return receipt at River Gate; circulation materials checked by the shift lead each Wednesday.
        CH-006|desk card at Linden Market; circulation materials checked by the shift lead each Friday.
        CH-007|branch board at Canal Steps; circulation materials checked by the shift lead each Sunday.
        CH-008|pickup slip at River Gate; circulation materials checked by the shift lead each Wednesday.
        CH-009|volunteer folder at Cedar Walk; circulation materials checked by the shift lead each Friday.
        CH-010|return receipt at Canal Steps; circulation materials checked by the shift lead each Sunday.
        CH-011|desk card at River Gate; circulation materials checked by the shift lead each Wednesday.
        CH-012|branch board at Cedar Walk; circulation materials checked by the shift lead each Friday.
        CH-013|pickup slip at Canal Steps; circulation materials checked by the shift lead each Sunday.
        CH-014|volunteer folder at West Arcade; circulation materials checked by the shift lead each Wednesday.
        CH-015|return receipt at Cedar Walk; circulation materials checked by the shift lead each Friday.
        CH-016|desk card at Canal Steps; circulation materials checked by the shift lead each Sunday.
        CH-017|branch board at West Arcade; circulation materials checked by the shift lead each Wednesday.
        CH-018|pickup slip at Cedar Walk; circulation materials checked by the shift lead each Friday.
        CH-019|volunteer folder at Elm House; circulation materials checked by the shift lead each Sunday.
        CH-020|return receipt at West Arcade; circulation materials checked by the shift lead each Wednesday.
        CH-021|desk card at Cedar Walk; circulation materials checked by the shift lead each Friday.
        CH-022|branch board at Elm House; circulation materials checked by the shift lead each Sunday.
        CH-023|pickup slip at West Arcade; circulation materials checked by the shift lead each Wednesday.
        CH-024|volunteer folder at Alder Hall; circulation materials checked by the shift lead each Friday.
        CH-025|return receipt at Elm House; circulation materials checked by the shift lead each Sunday.
        CH-026|desk card at West Arcade; circulation materials checked by the shift lead each Wednesday.
        CH-027|branch board at Alder Hall; circulation materials checked by the shift lead each Friday.
        CH-028|pickup slip at Elm House; circulation materials checked by the shift lead each Sunday.
        CH-029|volunteer folder at Willow Lane; circulation materials checked by the shift lead each Wednesday.
        CH-030|return receipt at Alder Hall; circulation materials checked by the shift lead each Friday.
        CH-031|desk card at Elm House; circulation materials checked by the shift lead each Sunday.
        CH-032|branch board at Willow Lane; circulation materials checked by the shift lead each Wednesday.
        CH-033|pickup slip at Alder Hall; circulation materials checked by the shift lead each Friday.
        CH-034|volunteer folder at East Terrace; circulation materials checked by the shift lead each Sunday.
        CH-035|return receipt at Willow Lane; circulation materials checked by the shift lead each Wednesday.
        CH-036|desk card at Alder Hall; circulation materials checked by the shift lead each Friday.
        CH-037|branch board at East Terrace; circulation materials checked by the shift lead each Sunday.
        CH-038|pickup slip at Willow Lane; circulation materials checked by the shift lead each Wednesday.
        CH-039|volunteer folder at Pine Square; circulation materials checked by the shift lead each Friday.
        CH-040|return receipt at East Terrace; circulation materials checked by the shift lead each Sunday.
        CH-041|desk card at Willow Lane; circulation materials checked by the shift lead each Wednesday.
        CH-042|branch board at Pine Square; circulation materials checked by the shift lead each Friday.
        CH-043|pickup slip at East Terrace; circulation materials checked by the shift lead each Sunday.
        CH-044|volunteer folder at Maple Court; circulation materials checked by the shift lead each Wednesday.
        CH-045|return receipt at Pine Square; circulation materials checked by the shift lead each Friday.
        CH-046|desk card at East Terrace; circulation materials checked by the shift lead each Sunday.
        CH-047|branch board at Maple Court; circulation materials checked by the shift lead each Wednesday.
        CH-048|pickup slip at Pine Square; circulation materials checked by the shift lead each Friday.
        CH-049|volunteer folder at Linden Market; circulation materials checked by the shift lead each Sunday.
        CH-050|return receipt at Maple Court; circulation materials checked by the shift lead each Wednesday.
        CH-051|desk card at Pine Square; circulation materials checked by the shift lead each Friday.
        CH-052|branch board at Linden Market; circulation materials checked by the shift lead each Sunday.
        CH-053|pickup slip at Maple Court; circulation materials checked by the shift lead each Wednesday.
        CH-054|volunteer folder at River Gate; circulation materials checked by the shift lead each Friday.
        CH-055|return receipt at Linden Market; circulation materials checked by the shift lead each Sunday.
        CH-056|desk card at Maple Court; circulation materials checked by the shift lead each Wednesday.
        CH-057|branch board at River Gate; circulation materials checked by the shift lead each Friday.
        CH-058|pickup slip at Linden Market; circulation materials checked by the shift lead each Sunday.
        CH-059|volunteer folder at Canal Steps; circulation materials checked by the shift lead each Tuesday.
        CH-060|return receipt at River Gate; circulation materials checked by the shift lead each Friday.
        CH-061|desk card at Linden Market; circulation materials checked by the shift lead each Sunday.
        CH-062|branch board at Canal Steps; circulation materials checked by the shift lead each Tuesday.
        CH-063|pickup slip at River Gate; circulation materials checked by the shift lead each Friday.
        CH-064|volunteer folder at Cedar Walk; circulation materials checked by the shift lead each Sunday.
        CH-065|return receipt at Canal Steps; circulation materials checked by the shift lead each Tuesday.
        CH-066|desk card at River Gate; circulation materials checked by the shift lead each Friday.
        CH-067|branch board at Cedar Walk; circulation materials checked by the shift lead each Sunday.
        CH-068|pickup slip at Canal Steps; circulation materials checked by the shift lead each Tuesday.
        CH-069|volunteer folder at West Arcade; circulation materials checked by the shift lead each Friday.
        CH-070|return receipt at Cedar Walk; circulation materials checked by the shift lead each Sunday.
        CH-071|desk card at Canal Steps; circulation materials checked by the shift lead each Tuesday.
        CH-072|branch board at West Arcade; circulation materials checked by the shift lead each Friday.
        """;
    private static final Map<String, String> BY_CODE = load();

    private LoanChannel() {
    }

    public static Optional<String> describeLoanChannel(String code) {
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
