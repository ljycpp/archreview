package stock;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

public final class Inventory {
    public record Balance(String code, String item, String unit, String location, int onHand) {
    }

    private static final String OPENING_BALANCES = """
        ITEM-001|Filter discs|box|North Bench|36
        ITEM-002|Label rolls|roll|North Bench|49
        ITEM-003|Foam inserts|pack|North Bench|62
        ITEM-004|Cotton swabs|tray|North Bench|75
        ITEM-005|Weigh boats|sleeve|North Bench|88
        ITEM-006|Sample trays|bundle|North Bench|4
        ITEM-007|Wipe packs|rack|North Bench|17
        ITEM-008|Lens paper|box|North Bench|30
        ITEM-009|Transfer bags|roll|North Bench|43
        ITEM-010|Storage jars|pack|North Bench|56
        ITEM-011|Slide sleeves|tray|North Bench|69
        ITEM-012|Marker sets|sleeve|North Bench|82
        ITEM-013|Filter discs|bundle|Glass Annex|95
        ITEM-014|Label rolls|rack|Glass Annex|11
        ITEM-015|Foam inserts|box|Glass Annex|24
        ITEM-016|Cotton swabs|roll|Glass Annex|37
        ITEM-017|Weigh boats|pack|Glass Annex|50
        ITEM-018|Sample trays|tray|Glass Annex|63
        ITEM-019|Wipe packs|sleeve|Glass Annex|76
        ITEM-020|Lens paper|bundle|Glass Annex|89
        ITEM-021|Transfer bags|rack|Glass Annex|5
        ITEM-022|Storage jars|box|Glass Annex|18
        ITEM-023|Slide sleeves|roll|Glass Annex|31
        ITEM-024|Marker sets|pack|Glass Annex|44
        ITEM-025|Filter discs|tray|Media Prep|57
        ITEM-026|Label rolls|sleeve|Media Prep|70
        ITEM-027|Foam inserts|bundle|Media Prep|83
        ITEM-028|Cotton swabs|rack|Media Prep|96
        ITEM-029|Weigh boats|box|Media Prep|12
        ITEM-030|Sample trays|roll|Media Prep|25
        ITEM-031|Wipe packs|pack|Media Prep|38
        ITEM-032|Lens paper|tray|Media Prep|51
        ITEM-033|Transfer bags|sleeve|Media Prep|64
        ITEM-034|Storage jars|bundle|Media Prep|77
        ITEM-035|Slide sleeves|rack|Media Prep|90
        ITEM-036|Marker sets|box|Media Prep|6
        ITEM-037|Filter discs|roll|Shared Stores|19
        ITEM-038|Label rolls|pack|Shared Stores|32
        ITEM-039|Foam inserts|tray|Shared Stores|45
        ITEM-040|Cotton swabs|sleeve|Shared Stores|58
        ITEM-041|Weigh boats|bundle|Shared Stores|71
        ITEM-042|Sample trays|rack|Shared Stores|84
        ITEM-043|Wipe packs|box|Shared Stores|0
        ITEM-044|Lens paper|roll|Shared Stores|13
        ITEM-045|Transfer bags|pack|Shared Stores|26
        ITEM-046|Storage jars|tray|Shared Stores|39
        ITEM-047|Slide sleeves|sleeve|Shared Stores|52
        ITEM-048|Marker sets|bundle|Shared Stores|65
        ITEM-049|Filter discs|rack|Teaching Lab|78
        ITEM-050|Label rolls|box|Teaching Lab|91
        ITEM-051|Foam inserts|roll|Teaching Lab|7
        ITEM-052|Cotton swabs|pack|Teaching Lab|20
        ITEM-053|Weigh boats|tray|Teaching Lab|33
        ITEM-054|Sample trays|sleeve|Teaching Lab|46
        ITEM-055|Wipe packs|bundle|Teaching Lab|59
        ITEM-056|Lens paper|rack|Teaching Lab|72
        ITEM-057|Transfer bags|box|Teaching Lab|85
        ITEM-058|Storage jars|roll|Teaching Lab|1
        ITEM-059|Slide sleeves|pack|Teaching Lab|14
        ITEM-060|Marker sets|tray|Teaching Lab|27
        ITEM-061|Filter discs|sleeve|Sample Room|40
        ITEM-062|Label rolls|bundle|Sample Room|53
        ITEM-063|Foam inserts|rack|Sample Room|66
        ITEM-064|Cotton swabs|box|Sample Room|79
        ITEM-065|Weigh boats|roll|Sample Room|92
        ITEM-066|Sample trays|pack|Sample Room|8
        ITEM-067|Wipe packs|tray|Sample Room|21
        ITEM-068|Lens paper|sleeve|Sample Room|34
        ITEM-069|Transfer bags|bundle|Sample Room|47
        ITEM-070|Storage jars|rack|Sample Room|60
        ITEM-071|Slide sleeves|box|Sample Room|73
        ITEM-072|Marker sets|roll|Sample Room|86
        ITEM-073|Filter discs|pack|West Workshop|2
        ITEM-074|Label rolls|tray|West Workshop|15
        ITEM-075|Foam inserts|sleeve|West Workshop|28
        ITEM-076|Cotton swabs|bundle|West Workshop|41
        ITEM-077|Weigh boats|rack|West Workshop|54
        ITEM-078|Sample trays|box|West Workshop|67
        ITEM-079|Wipe packs|roll|West Workshop|80
        ITEM-080|Lens paper|pack|West Workshop|93
        ITEM-081|Transfer bags|tray|West Workshop|9
        ITEM-082|Storage jars|sleeve|West Workshop|22
        ITEM-083|Slide sleeves|bundle|West Workshop|35
        ITEM-084|Marker sets|rack|West Workshop|48
        ITEM-085|Filter discs|box|Weighing Room|61
        ITEM-086|Label rolls|roll|Weighing Room|74
        ITEM-087|Foam inserts|pack|Weighing Room|87
        ITEM-088|Cotton swabs|tray|Weighing Room|3
        ITEM-089|Weigh boats|sleeve|Weighing Room|16
        ITEM-090|Sample trays|bundle|Weighing Room|29
        ITEM-091|Wipe packs|rack|Weighing Room|42
        ITEM-092|Lens paper|box|Weighing Room|55
        ITEM-093|Transfer bags|roll|Weighing Room|68
        ITEM-094|Storage jars|pack|Weighing Room|81
        ITEM-095|Slide sleeves|tray|Weighing Room|94
        ITEM-096|Marker sets|sleeve|Weighing Room|10
        ITEM-097|Filter discs|bundle|Calibration Desk|23
        ITEM-098|Label rolls|rack|Calibration Desk|36
        ITEM-099|Foam inserts|box|Calibration Desk|49
        ITEM-100|Cotton swabs|roll|Calibration Desk|62
        ITEM-101|Weigh boats|pack|Calibration Desk|75
        ITEM-102|Sample trays|tray|Calibration Desk|88
        ITEM-103|Wipe packs|sleeve|Calibration Desk|4
        ITEM-104|Lens paper|bundle|Calibration Desk|17
        ITEM-105|Transfer bags|rack|Calibration Desk|30
        ITEM-106|Storage jars|box|Calibration Desk|43
        ITEM-107|Slide sleeves|roll|Calibration Desk|56
        ITEM-108|Marker sets|pack|Calibration Desk|69
        """;

    private final Map<String, Balance> entries = new LinkedHashMap<>();

    public static Inventory fromOpeningBalances() {
        Inventory result = new Inventory();
        for (String row : OPENING_BALANCES.lines().toList()) {
            String[] columns = row.split("\\|", -1);
            Balance balance = new Balance(columns[0], columns[1], columns[2], columns[3],
                    Integer.parseInt(columns[4]));
            if (result.entries.putIfAbsent(balance.code(), balance) != null) {
                throw new IllegalStateException("Duplicate stock item: " + balance.code());
            }
        }
        return result;
    }

    public Optional<Balance> findBalance(String itemCode) {
        return Optional.ofNullable(entries.get(itemCode));
    }

    public Balance issue(String itemCode, int quantity) {
        Balance before = entries.get(itemCode);
        if (before == null || quantity < 0 || quantity > before.onHand()) {
            throw new IllegalArgumentException("Cannot issue the requested balance.");
        }
        Balance after = new Balance(before.code(), before.item(), before.unit(), before.location(),
                before.onHand() - quantity);
        entries.put(itemCode, after);
        return after;
    }

    public static Optional<String> stockReference(String kind, String code) {
        return switch (kind) {
            case "supplier" -> SupplierDirectory.lookupSupplier(code);
            case "storage" -> StorageMap.findStorageArea(code);
            default -> Optional.empty();
        };
    }
}
