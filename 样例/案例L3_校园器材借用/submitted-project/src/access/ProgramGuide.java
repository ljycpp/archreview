package access;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Equipment preparation guidance for scheduled programs. */
public final class ProgramGuide {
    private static final String DIRECTORY = """
        PGM-001|orientation week / course groups: confirm equipment needs with Cedar Studio before opening day.
        PGM-002|assessment week / event stewards: confirm equipment needs with Union Hall before opening day.
        PGM-003|project week / workshop staff: confirm equipment needs with Design Lab before opening day.
        PGM-004|summer briefing / studio monitors: confirm equipment needs with Hillside Center before opening day.
        PGM-005|midterm period / event stewards: confirm equipment needs with Union Hall before opening day.
        PGM-006|arrival weekend / society teams: confirm equipment needs with Design Lab before opening day.
        PGM-007|reading week / studio monitors: confirm equipment needs with Hillside Center before opening day.
        PGM-008|orientation week / event stewards: confirm equipment needs with Union Hall before opening day.
        PGM-009|assessment week / society teams: confirm equipment needs with Design Lab before opening day.
        PGM-010|project week / studio monitors: confirm equipment needs with Hillside Center before opening day.
        PGM-011|summer briefing / orientation groups: confirm equipment needs with Union Hall before opening day.
        PGM-012|midterm period / society teams: confirm equipment needs with Design Lab before opening day.
        PGM-013|arrival weekend / coaching staff: confirm equipment needs with Hillside Center before opening day.
        PGM-014|reading week / orientation groups: confirm equipment needs with Union Hall before opening day.
        PGM-015|orientation week / society teams: confirm equipment needs with Design Lab before opening day.
        PGM-016|assessment week / coaching staff: confirm equipment needs with Hillside Center before opening day.
        PGM-017|project week / orientation groups: confirm equipment needs with Union Hall before opening day.
        PGM-018|summer briefing / course groups: confirm equipment needs with Design Lab before opening day.
        PGM-019|midterm period / coaching staff: confirm equipment needs with Hillside Center before opening day.
        PGM-020|arrival weekend / workshop staff: confirm equipment needs with Union Hall before opening day.
        PGM-021|reading week / course groups: confirm equipment needs with Design Lab before opening day.
        PGM-022|orientation week / coaching staff: confirm equipment needs with Hillside Center before opening day.
        PGM-023|assessment week / workshop staff: confirm equipment needs with Union Hall before opening day.
        PGM-024|project week / course groups: confirm equipment needs with Design Lab before opening day.
        PGM-025|summer briefing / event stewards: confirm equipment needs with Hillside Center before opening day.
        PGM-026|midterm period / workshop staff: confirm equipment needs with Union Hall before opening day.
        PGM-027|arrival weekend / studio monitors: confirm equipment needs with Field House before opening day.
        PGM-028|reading week / event stewards: confirm equipment needs with Hillside Center before opening day.
        PGM-029|orientation week / workshop staff: confirm equipment needs with Union Hall before opening day.
        PGM-030|assessment week / studio monitors: confirm equipment needs with Field House before opening day.
        PGM-031|project week / event stewards: confirm equipment needs with Hillside Center before opening day.
        PGM-032|summer briefing / society teams: confirm equipment needs with Union Hall before opening day.
        PGM-033|midterm period / studio monitors: confirm equipment needs with Field House before opening day.
        PGM-034|arrival weekend / orientation groups: confirm equipment needs with Hillside Center before opening day.
        PGM-035|reading week / society teams: confirm equipment needs with Union Hall before opening day.
        PGM-036|orientation week / studio monitors: confirm equipment needs with Field House before opening day.
        PGM-037|assessment week / orientation groups: confirm equipment needs with Hillside Center before opening day.
        PGM-038|project week / society teams: confirm equipment needs with Union Hall before opening day.
        PGM-039|summer briefing / coaching staff: confirm equipment needs with Field House before opening day.
        PGM-040|midterm period / orientation groups: confirm equipment needs with Hillside Center before opening day.
        PGM-041|arrival weekend / course groups: confirm equipment needs with Union Hall before opening day.
        PGM-042|reading week / coaching staff: confirm equipment needs with Field House before opening day.
        PGM-043|orientation week / orientation groups: confirm equipment needs with Hillside Center before opening day.
        PGM-044|assessment week / course groups: confirm equipment needs with Union Hall before opening day.
        PGM-045|project week / coaching staff: confirm equipment needs with Field House before opening day.
        PGM-046|summer briefing / workshop staff: confirm equipment needs with Hillside Center before opening day.
        PGM-047|midterm period / course groups: confirm equipment needs with Union Hall before opening day.
        PGM-048|arrival weekend / event stewards: confirm equipment needs with Field House before opening day.
        PGM-049|reading week / workshop staff: confirm equipment needs with Hillside Center before opening day.
        PGM-050|orientation week / course groups: confirm equipment needs with Union Hall before opening day.
        PGM-051|assessment week / event stewards: confirm equipment needs with Field House before opening day.
        PGM-052|project week / workshop staff: confirm equipment needs with Hillside Center before opening day.
        PGM-053|summer briefing / studio monitors: confirm equipment needs with North Gym before opening day.
        PGM-054|midterm period / event stewards: confirm equipment needs with Field House before opening day.
        PGM-055|arrival weekend / society teams: confirm equipment needs with Hillside Center before opening day.
        PGM-056|reading week / studio monitors: confirm equipment needs with North Gym before opening day.
        PGM-057|orientation week / event stewards: confirm equipment needs with Field House before opening day.
        PGM-058|assessment week / society teams: confirm equipment needs with Hillside Center before opening day.
        PGM-059|project week / studio monitors: confirm equipment needs with North Gym before opening day.
        PGM-060|summer briefing / orientation groups: confirm equipment needs with Field House before opening day.
        PGM-061|midterm period / society teams: confirm equipment needs with Hillside Center before opening day.
        PGM-062|arrival weekend / coaching staff: confirm equipment needs with North Gym before opening day.
        PGM-063|reading week / orientation groups: confirm equipment needs with Field House before opening day.
        PGM-064|orientation week / society teams: confirm equipment needs with Hillside Center before opening day.
        PGM-065|assessment week / coaching staff: confirm equipment needs with North Gym before opening day.
        PGM-066|project week / orientation groups: confirm equipment needs with Field House before opening day.
        PGM-067|summer briefing / course groups: confirm equipment needs with Hillside Center before opening day.
        PGM-068|midterm period / coaching staff: confirm equipment needs with North Gym before opening day.
        PGM-069|arrival weekend / workshop staff: confirm equipment needs with Field House before opening day.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ProgramGuide() {
    }

    public static Optional<String> findProgramGuidance(String code) {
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
