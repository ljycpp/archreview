package equipment;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

public final class AssetRegistry {
    private static final String REGISTER = """
        EQ-001|Tripod kit|Cedar Studio|3|GENERAL|READY
        EQ-002|Projector cart|Cedar Studio|4|GENERAL|MAINTENANCE
        EQ-003|Meter set|Cedar Studio|5|STAFF|READY
        EQ-004|Folding stand|Cedar Studio|6|GENERAL|READY
        EQ-005|Audio recorder|Cedar Studio|7|GENERAL|READY
        EQ-006|Cable case|Cedar Studio|8|GENERAL|READY
        EQ-007|Drawing board|Cedar Studio|9|GENERAL|READY
        EQ-008|Portable timer|Cedar Studio|3|GENERAL|READY
        EQ-009|Training mat|Cedar Studio|4|GENERAL|READY
        EQ-010|Lighting stand|Cedar Studio|5|GENERAL|READY
        EQ-011|Scoreboard kit|Cedar Studio|6|GENERAL|READY
        EQ-012|Presentation remote|Cedar Studio|7|GENERAL|READY
        EQ-013|Measuring wheel|Cedar Studio|8|GENERAL|READY
        EQ-014|Tool roll|Cedar Studio|9|STAFF|READY
        EQ-015|Tripod kit|Science East|3|GENERAL|MAINTENANCE
        EQ-016|Projector cart|Science East|4|GENERAL|READY
        EQ-017|Meter set|Science East|5|GENERAL|READY
        EQ-018|Folding stand|Science East|6|GENERAL|READY
        EQ-019|Audio recorder|Science East|7|GENERAL|READY
        EQ-020|Cable case|Science East|8|GENERAL|READY
        EQ-021|Drawing board|Science East|9|GENERAL|READY
        EQ-022|Portable timer|Science East|3|GENERAL|READY
        EQ-023|Training mat|Science East|4|GENERAL|READY
        EQ-024|Lighting stand|Science East|5|GENERAL|READY
        EQ-025|Scoreboard kit|Science East|6|STAFF|READY
        EQ-026|Presentation remote|Science East|7|GENERAL|READY
        EQ-027|Measuring wheel|Science East|8|GENERAL|READY
        EQ-028|Tool roll|Science East|9|GENERAL|MAINTENANCE
        EQ-029|Tripod kit|North Gym|3|GENERAL|READY
        EQ-030|Projector cart|North Gym|4|GENERAL|READY
        EQ-031|Meter set|North Gym|5|GENERAL|READY
        EQ-032|Folding stand|North Gym|6|GENERAL|READY
        EQ-033|Audio recorder|North Gym|7|GENERAL|READY
        EQ-034|Cable case|North Gym|8|GENERAL|READY
        EQ-035|Drawing board|North Gym|9|GENERAL|READY
        EQ-036|Portable timer|North Gym|3|STAFF|READY
        EQ-037|Training mat|North Gym|4|GENERAL|READY
        EQ-038|Lighting stand|North Gym|5|GENERAL|READY
        EQ-039|Scoreboard kit|North Gym|6|GENERAL|READY
        EQ-040|Presentation remote|North Gym|7|GENERAL|READY
        EQ-041|Measuring wheel|North Gym|8|GENERAL|MAINTENANCE
        EQ-042|Tool roll|North Gym|9|GENERAL|READY
        EQ-043|Tripod kit|Union Hall|3|GENERAL|READY
        EQ-044|Projector cart|Union Hall|4|GENERAL|READY
        EQ-045|Meter set|Union Hall|5|GENERAL|READY
        EQ-046|Folding stand|Union Hall|6|GENERAL|READY
        EQ-047|Audio recorder|Union Hall|7|STAFF|READY
        EQ-048|Cable case|Union Hall|8|GENERAL|READY
        EQ-049|Drawing board|Union Hall|9|GENERAL|READY
        EQ-050|Portable timer|Union Hall|3|GENERAL|READY
        EQ-051|Training mat|Union Hall|4|GENERAL|READY
        EQ-052|Lighting stand|Union Hall|5|GENERAL|READY
        EQ-053|Scoreboard kit|Union Hall|6|GENERAL|READY
        EQ-054|Presentation remote|Union Hall|7|GENERAL|MAINTENANCE
        EQ-055|Measuring wheel|Union Hall|8|GENERAL|READY
        EQ-056|Tool roll|Union Hall|9|GENERAL|READY
        EQ-057|Tripod kit|Arts Loft|3|GENERAL|READY
        EQ-058|Projector cart|Arts Loft|4|STAFF|READY
        EQ-059|Meter set|Arts Loft|5|GENERAL|READY
        EQ-060|Folding stand|Arts Loft|6|GENERAL|READY
        EQ-061|Audio recorder|Arts Loft|7|GENERAL|READY
        EQ-062|Cable case|Arts Loft|8|GENERAL|READY
        EQ-063|Drawing board|Arts Loft|9|GENERAL|READY
        EQ-064|Portable timer|Arts Loft|3|GENERAL|READY
        EQ-065|Training mat|Arts Loft|4|GENERAL|READY
        EQ-066|Lighting stand|Arts Loft|5|GENERAL|READY
        EQ-067|Scoreboard kit|Arts Loft|6|GENERAL|MAINTENANCE
        EQ-068|Presentation remote|Arts Loft|7|GENERAL|READY
        EQ-069|Measuring wheel|Arts Loft|8|STAFF|READY
        EQ-070|Tool roll|Arts Loft|9|GENERAL|READY
        EQ-071|Tripod kit|Maple Library|3|GENERAL|READY
        EQ-072|Projector cart|Maple Library|4|GENERAL|READY
        EQ-073|Meter set|Maple Library|5|GENERAL|READY
        EQ-074|Folding stand|Maple Library|6|GENERAL|READY
        EQ-075|Audio recorder|Maple Library|7|GENERAL|READY
        EQ-076|Cable case|Maple Library|8|GENERAL|READY
        EQ-077|Drawing board|Maple Library|9|GENERAL|READY
        EQ-078|Portable timer|Maple Library|3|GENERAL|READY
        EQ-079|Training mat|Maple Library|4|GENERAL|READY
        EQ-080|Lighting stand|Maple Library|5|STAFF|MAINTENANCE
        EQ-081|Scoreboard kit|Maple Library|6|GENERAL|READY
        EQ-082|Presentation remote|Maple Library|7|GENERAL|READY
        EQ-083|Measuring wheel|Maple Library|8|GENERAL|READY
        EQ-084|Tool roll|Maple Library|9|GENERAL|READY
        EQ-085|Tripod kit|Field House|3|GENERAL|READY
        EQ-086|Projector cart|Field House|4|GENERAL|READY
        EQ-087|Meter set|Field House|5|GENERAL|READY
        EQ-088|Folding stand|Field House|6|GENERAL|READY
        EQ-089|Audio recorder|Field House|7|GENERAL|READY
        EQ-090|Cable case|Field House|8|GENERAL|READY
        EQ-091|Drawing board|Field House|9|STAFF|READY
        EQ-092|Portable timer|Field House|3|GENERAL|READY
        EQ-093|Training mat|Field House|4|GENERAL|MAINTENANCE
        EQ-094|Lighting stand|Field House|5|GENERAL|READY
        EQ-095|Scoreboard kit|Field House|6|GENERAL|READY
        EQ-096|Presentation remote|Field House|7|GENERAL|READY
        EQ-097|Measuring wheel|Field House|8|GENERAL|READY
        EQ-098|Tool roll|Field House|9|GENERAL|READY
        EQ-099|Tripod kit|Design Lab|3|GENERAL|READY
        EQ-100|Projector cart|Design Lab|4|GENERAL|READY
        EQ-101|Meter set|Design Lab|5|GENERAL|READY
        EQ-102|Folding stand|Design Lab|6|STAFF|READY
        EQ-103|Audio recorder|Design Lab|7|GENERAL|READY
        EQ-104|Cable case|Design Lab|8|GENERAL|READY
        EQ-105|Drawing board|Design Lab|9|GENERAL|READY
        EQ-106|Portable timer|Design Lab|3|GENERAL|MAINTENANCE
        EQ-107|Training mat|Design Lab|4|GENERAL|READY
        EQ-108|Lighting stand|Design Lab|5|GENERAL|READY
        EQ-109|Scoreboard kit|Design Lab|6|GENERAL|READY
        EQ-110|Presentation remote|Design Lab|7|GENERAL|READY
        EQ-111|Measuring wheel|Design Lab|8|GENERAL|READY
        EQ-112|Tool roll|Design Lab|9|GENERAL|READY
        EQ-113|Tripod kit|South Court|3|STAFF|READY
        EQ-114|Projector cart|South Court|4|GENERAL|READY
        EQ-115|Meter set|South Court|5|GENERAL|READY
        EQ-116|Folding stand|South Court|6|GENERAL|READY
        EQ-117|Audio recorder|South Court|7|GENERAL|READY
        EQ-118|Cable case|South Court|8|GENERAL|READY
        EQ-119|Drawing board|South Court|9|GENERAL|MAINTENANCE
        EQ-120|Portable timer|South Court|3|GENERAL|READY
        EQ-121|Training mat|South Court|4|GENERAL|READY
        EQ-122|Lighting stand|South Court|5|GENERAL|READY
        EQ-123|Scoreboard kit|South Court|6|GENERAL|READY
        EQ-124|Presentation remote|South Court|7|STAFF|READY
        EQ-125|Measuring wheel|South Court|8|GENERAL|READY
        EQ-126|Tool roll|South Court|9|GENERAL|READY
        EQ-127|Tripod kit|Orchard Annex|3|GENERAL|READY
        EQ-128|Projector cart|Orchard Annex|4|GENERAL|READY
        EQ-129|Meter set|Orchard Annex|5|GENERAL|READY
        EQ-130|Folding stand|Orchard Annex|6|GENERAL|READY
        """;
    private static final Map<String, Asset> ASSETS = readAssets();

    private AssetRegistry() {
    }

    public static Optional<Asset> locateAsset(String code) {
        return Optional.ofNullable(ASSETS.get(code));
    }

    public static Optional<String> lookupEquipmentReference(String kind, String code) {
        return switch (kind) {
            case "care" -> CareGuide.readCareCard(code);
            case "shelf" -> StorageLocations.locateEquipmentShelf(code);
            default -> Optional.empty();
        };
    }

    private static Map<String, Asset> readAssets() {
        Map<String, Asset> assets = new HashMap<>();
        for (String row : REGISTER.lines().toList()) {
            String[] columns = row.split("\\|", -1);
            Asset asset = new Asset(columns[0], columns[1], columns[2], Integer.parseInt(columns[3]),
                    Asset.Access.valueOf(columns[4]), Asset.Condition.valueOf(columns[5]));
            if (assets.putIfAbsent(asset.code(), asset) != null) {
                throw new IllegalStateException("Duplicate asset: " + asset.code());
            }
        }
        return Map.copyOf(assets);
    }
}
