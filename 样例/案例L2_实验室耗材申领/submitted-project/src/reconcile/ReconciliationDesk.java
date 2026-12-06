package reconcile;

import java.util.Optional;

public final class ReconciliationDesk {
    private static final String COUNT_SHEETS = """
        3|ITEM-001|31|33|North Bench
        3|ITEM-002|44|44|North Bench
        3|ITEM-003|57|57|North Bench
        3|ITEM-004|70|70|North Bench
        3|ITEM-005|83|83|North Bench
        3|ITEM-006|10|10|North Bench
        3|ITEM-007|23|23|North Bench
        3|ITEM-008|36|36|North Bench
        3|ITEM-009|49|49|North Bench
        3|ITEM-010|62|62|North Bench
        3|ITEM-011|75|75|North Bench
        3|ITEM-012|2|2|North Bench
        3|ITEM-013|15|15|Glass Annex
        3|ITEM-014|28|28|Glass Annex
        3|ITEM-015|41|41|Glass Annex
        3|ITEM-016|54|54|Glass Annex
        3|ITEM-017|67|67|Glass Annex
        3|ITEM-018|80|80|Glass Annex
        3|ITEM-019|7|7|Glass Annex
        3|ITEM-020|20|22|Glass Annex
        3|ITEM-021|33|33|Glass Annex
        3|ITEM-022|46|46|Glass Annex
        3|ITEM-023|59|59|Glass Annex
        3|ITEM-024|72|72|Glass Annex
        3|ITEM-025|85|85|Media Prep
        3|ITEM-026|12|12|Media Prep
        3|ITEM-027|25|25|Media Prep
        3|ITEM-028|38|38|Media Prep
        3|ITEM-029|51|51|Media Prep
        3|ITEM-030|64|64|Media Prep
        3|ITEM-031|77|77|Media Prep
        3|ITEM-032|4|4|Media Prep
        3|ITEM-033|17|17|Media Prep
        3|ITEM-034|30|30|Media Prep
        3|ITEM-035|43|43|Media Prep
        3|ITEM-036|56|56|Media Prep
        3|ITEM-037|69|69|Shared Stores
        3|ITEM-038|82|82|Shared Stores
        3|ITEM-039|9|11|Shared Stores
        3|ITEM-040|22|22|Shared Stores
        3|ITEM-041|35|35|Shared Stores
        3|ITEM-042|48|48|Shared Stores
        3|ITEM-043|61|61|Shared Stores
        3|ITEM-044|74|74|Shared Stores
        3|ITEM-045|1|1|Shared Stores
        3|ITEM-046|14|14|Shared Stores
        3|ITEM-047|27|27|Shared Stores
        3|ITEM-048|40|40|Shared Stores
        3|ITEM-049|53|53|Teaching Lab
        3|ITEM-050|66|66|Teaching Lab
        3|ITEM-051|79|79|Teaching Lab
        3|ITEM-052|6|6|Teaching Lab
        3|ITEM-053|19|19|Teaching Lab
        3|ITEM-054|32|32|Teaching Lab
        3|ITEM-055|45|45|Teaching Lab
        3|ITEM-056|58|58|Teaching Lab
        3|ITEM-057|71|71|Teaching Lab
        3|ITEM-058|84|0|Teaching Lab
        3|ITEM-059|11|11|Teaching Lab
        3|ITEM-060|24|24|Teaching Lab
        3|ITEM-061|37|37|Sample Room
        3|ITEM-062|50|50|Sample Room
        3|ITEM-063|63|63|Sample Room
        3|ITEM-064|76|76|Sample Room
        3|ITEM-065|3|3|Sample Room
        3|ITEM-066|16|16|Sample Room
        3|ITEM-067|29|29|Sample Room
        3|ITEM-068|42|42|Sample Room
        3|ITEM-069|55|55|Sample Room
        3|ITEM-070|68|68|Sample Room
        3|ITEM-071|81|81|Sample Room
        3|ITEM-072|8|8|Sample Room
        3|ITEM-073|21|21|West Workshop
        3|ITEM-074|34|34|West Workshop
        3|ITEM-075|47|47|West Workshop
        3|ITEM-076|60|60|West Workshop
        3|ITEM-077|73|75|West Workshop
        3|ITEM-078|0|0|West Workshop
        3|ITEM-079|13|13|West Workshop
        3|ITEM-080|26|26|West Workshop
        3|ITEM-081|39|39|West Workshop
        3|ITEM-082|52|52|West Workshop
        3|ITEM-083|65|65|West Workshop
        3|ITEM-084|78|78|West Workshop
        3|ITEM-085|5|5|Weighing Room
        3|ITEM-086|18|18|Weighing Room
        3|ITEM-087|31|31|Weighing Room
        3|ITEM-088|44|44|Weighing Room
        3|ITEM-089|57|57|Weighing Room
        3|ITEM-090|70|70|Weighing Room
        3|ITEM-091|83|83|Weighing Room
        3|ITEM-092|10|10|Weighing Room
        3|ITEM-093|23|23|Weighing Room
        3|ITEM-094|36|36|Weighing Room
        3|ITEM-095|49|49|Weighing Room
        3|ITEM-096|62|64|Weighing Room
        3|ITEM-097|75|75|Calibration Desk
        3|ITEM-098|2|2|Calibration Desk
        3|ITEM-099|15|15|Calibration Desk
        3|ITEM-100|28|28|Calibration Desk
        3|ITEM-101|41|41|Calibration Desk
        3|ITEM-102|54|54|Calibration Desk
        3|ITEM-103|67|67|Calibration Desk
        3|ITEM-104|80|80|Calibration Desk
        3|ITEM-105|7|7|Calibration Desk
        3|ITEM-106|20|20|Calibration Desk
        3|ITEM-107|33|33|Calibration Desk
        3|ITEM-108|46|46|Calibration Desk
        4|ITEM-001|38|40|North Bench
        4|ITEM-002|51|51|North Bench
        4|ITEM-003|64|64|North Bench
        4|ITEM-004|77|77|North Bench
        4|ITEM-005|4|4|North Bench
        4|ITEM-006|17|17|North Bench
        4|ITEM-007|30|30|North Bench
        4|ITEM-008|43|43|North Bench
        4|ITEM-009|56|56|North Bench
        4|ITEM-010|69|69|North Bench
        4|ITEM-011|82|82|North Bench
        4|ITEM-012|9|9|North Bench
        4|ITEM-013|22|22|Glass Annex
        4|ITEM-014|35|35|Glass Annex
        4|ITEM-015|48|48|Glass Annex
        4|ITEM-016|61|61|Glass Annex
        4|ITEM-017|74|74|Glass Annex
        4|ITEM-018|1|1|Glass Annex
        4|ITEM-019|14|14|Glass Annex
        4|ITEM-020|27|29|Glass Annex
        4|ITEM-021|40|40|Glass Annex
        4|ITEM-022|53|53|Glass Annex
        4|ITEM-023|66|66|Glass Annex
        4|ITEM-024|79|79|Glass Annex
        4|ITEM-025|6|6|Media Prep
        4|ITEM-026|19|19|Media Prep
        4|ITEM-027|32|32|Media Prep
        4|ITEM-028|45|45|Media Prep
        4|ITEM-029|58|58|Media Prep
        4|ITEM-030|71|71|Media Prep
        4|ITEM-031|84|84|Media Prep
        4|ITEM-032|11|11|Media Prep
        4|ITEM-033|24|24|Media Prep
        4|ITEM-034|37|37|Media Prep
        4|ITEM-035|50|50|Media Prep
        4|ITEM-036|63|63|Media Prep
        4|ITEM-037|76|76|Shared Stores
        4|ITEM-038|3|3|Shared Stores
        4|ITEM-039|16|18|Shared Stores
        4|ITEM-040|29|29|Shared Stores
        4|ITEM-041|42|42|Shared Stores
        4|ITEM-042|55|55|Shared Stores
        4|ITEM-043|68|68|Shared Stores
        4|ITEM-044|81|81|Shared Stores
        4|ITEM-045|8|8|Shared Stores
        4|ITEM-046|21|21|Shared Stores
        4|ITEM-047|34|34|Shared Stores
        4|ITEM-048|47|47|Shared Stores
        4|ITEM-049|60|60|Teaching Lab
        4|ITEM-050|73|73|Teaching Lab
        4|ITEM-051|0|0|Teaching Lab
        4|ITEM-052|13|13|Teaching Lab
        4|ITEM-053|26|26|Teaching Lab
        4|ITEM-054|39|39|Teaching Lab
        4|ITEM-055|52|52|Teaching Lab
        4|ITEM-056|65|65|Teaching Lab
        4|ITEM-057|78|78|Teaching Lab
        4|ITEM-058|5|7|Teaching Lab
        4|ITEM-059|18|18|Teaching Lab
        4|ITEM-060|31|31|Teaching Lab
        4|ITEM-061|44|44|Sample Room
        4|ITEM-062|57|57|Sample Room
        4|ITEM-063|70|70|Sample Room
        4|ITEM-064|83|83|Sample Room
        4|ITEM-065|10|10|Sample Room
        4|ITEM-066|23|23|Sample Room
        4|ITEM-067|36|36|Sample Room
        4|ITEM-068|49|49|Sample Room
        4|ITEM-069|62|62|Sample Room
        4|ITEM-070|75|75|Sample Room
        4|ITEM-071|2|2|Sample Room
        4|ITEM-072|15|15|Sample Room
        4|ITEM-073|28|28|West Workshop
        4|ITEM-074|41|41|West Workshop
        4|ITEM-075|54|54|West Workshop
        4|ITEM-076|67|67|West Workshop
        4|ITEM-077|80|82|West Workshop
        4|ITEM-078|7|7|West Workshop
        4|ITEM-079|20|20|West Workshop
        4|ITEM-080|33|33|West Workshop
        4|ITEM-081|46|46|West Workshop
        4|ITEM-082|59|59|West Workshop
        4|ITEM-083|72|72|West Workshop
        4|ITEM-084|85|85|West Workshop
        4|ITEM-085|12|12|Weighing Room
        4|ITEM-086|25|25|Weighing Room
        4|ITEM-087|38|38|Weighing Room
        4|ITEM-088|51|51|Weighing Room
        4|ITEM-089|64|64|Weighing Room
        4|ITEM-090|77|77|Weighing Room
        4|ITEM-091|4|4|Weighing Room
        4|ITEM-092|17|17|Weighing Room
        4|ITEM-093|30|30|Weighing Room
        4|ITEM-094|43|43|Weighing Room
        4|ITEM-095|56|56|Weighing Room
        4|ITEM-096|69|71|Weighing Room
        4|ITEM-097|82|82|Calibration Desk
        4|ITEM-098|9|9|Calibration Desk
        4|ITEM-099|22|22|Calibration Desk
        4|ITEM-100|35|35|Calibration Desk
        4|ITEM-101|48|48|Calibration Desk
        4|ITEM-102|61|61|Calibration Desk
        4|ITEM-103|74|74|Calibration Desk
        4|ITEM-104|1|1|Calibration Desk
        4|ITEM-105|14|14|Calibration Desk
        4|ITEM-106|27|27|Calibration Desk
        4|ITEM-107|40|40|Calibration Desk
        4|ITEM-108|53|53|Calibration Desk
        """;

    private ReconciliationDesk() {
    }

    public static Optional<String> compareCount(int month, String itemCode) {
        String key = month + "|" + itemCode + "|";
        return COUNT_SHEETS.lines().filter(row -> row.startsWith(key)).findFirst()
                .map(ReconciliationDesk::formatDifference);
    }

    private static String formatDifference(String row) {
        String[] columns = row.split("\\|", -1);
        int expected = Integer.parseInt(columns[2]);
        int counted = Integer.parseInt(columns[3]);
        return columns[1] + " @ " + columns[4] + " | expected=" + expected
                + " counted=" + counted + " difference=" + (counted - expected);
    }

    public static Optional<String> reconcileReference(String kind, String code) {
        return switch (kind) {
            case "schedule" -> CycleCount.lookupCountSchedule(code);
            case "monthly" -> StockMonthReport.lookupMonthReport(code);
            default -> Optional.empty();
        };
    }
}
