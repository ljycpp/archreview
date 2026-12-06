package catalog;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

public final class BookCatalog {
    public enum ShelfState {
        AVAILABLE, ON_LOAN, WITHDRAWN
    }

    public record Copy(String number, String title, String branch, ShelfState state) {
    }

    private static final String COPIES = """
        BK-0001|Map of Everyday Trees|Maple Court|AVAILABLE
        BK-0002|The Ferry at Dawn|Willow Lane|WITHDRAWN
        BK-0003|Kitchen Windows|West Arcade|ON_LOAN
        BK-0004|Paths Around the Pond|River Gate|AVAILABLE
        BK-0005|Draw Your Neighborhood|Pine Square|WITHDRAWN
        BK-0006|Letters from the Garden|Alder Hall|ON_LOAN
        BK-0007|Notes on the Canal|Cedar Walk|AVAILABLE
        BK-0008|The Quiet Arcade|Linden Market|WITHDRAWN
        BK-0009|Clouds Over the Market|East Terrace|ON_LOAN
        BK-0010|Night Reading|Elm House|AVAILABLE
        BK-0011|Stories from Willow Lane|Canal Steps|WITHDRAWN
        BK-0012|Repairing Small Things|Maple Court|ON_LOAN
        BK-0013|Hills Beyond the School|Willow Lane|AVAILABLE
        BK-0014|A Year of Small Birds|West Arcade|WITHDRAWN
        BK-0015|Tales From the Courtyard|River Gate|ON_LOAN
        BK-0016|Map of Everyday Trees|Pine Square|AVAILABLE
        BK-0017|The Ferry at Dawn|Alder Hall|WITHDRAWN
        BK-0018|Kitchen Windows|Cedar Walk|ON_LOAN
        BK-0019|Paths Around the Pond|Linden Market|AVAILABLE
        BK-0020|Draw Your Neighborhood|East Terrace|WITHDRAWN
        BK-0021|Letters from the Garden|Elm House|ON_LOAN
        BK-0022|Notes on the Canal|Canal Steps|AVAILABLE
        BK-0023|The Quiet Arcade|Maple Court|WITHDRAWN
        BK-0024|Clouds Over the Market|Willow Lane|ON_LOAN
        BK-0025|Night Reading|West Arcade|AVAILABLE
        BK-0026|Stories from Willow Lane|River Gate|WITHDRAWN
        BK-0027|Repairing Small Things|Pine Square|ON_LOAN
        BK-0028|Hills Beyond the School|Alder Hall|AVAILABLE
        BK-0029|A Year of Small Birds|Cedar Walk|WITHDRAWN
        BK-0030|Tales From the Courtyard|Linden Market|ON_LOAN
        BK-0031|Map of Everyday Trees|East Terrace|AVAILABLE
        BK-0032|The Ferry at Dawn|Elm House|WITHDRAWN
        BK-0033|Kitchen Windows|Canal Steps|ON_LOAN
        BK-0034|Paths Around the Pond|Maple Court|AVAILABLE
        BK-0035|Draw Your Neighborhood|Willow Lane|WITHDRAWN
        BK-0036|Letters from the Garden|West Arcade|ON_LOAN
        BK-0037|Notes on the Canal|River Gate|AVAILABLE
        BK-0038|The Quiet Arcade|Pine Square|WITHDRAWN
        BK-0039|Clouds Over the Market|Alder Hall|ON_LOAN
        BK-0040|Night Reading|Cedar Walk|AVAILABLE
        BK-0041|Stories from Willow Lane|Linden Market|WITHDRAWN
        BK-0042|Repairing Small Things|East Terrace|ON_LOAN
        BK-0043|Hills Beyond the School|Elm House|AVAILABLE
        BK-0044|A Year of Small Birds|Canal Steps|WITHDRAWN
        BK-0045|Tales From the Courtyard|Maple Court|ON_LOAN
        BK-0046|Map of Everyday Trees|Willow Lane|AVAILABLE
        BK-0047|The Ferry at Dawn|West Arcade|WITHDRAWN
        BK-0048|Kitchen Windows|River Gate|ON_LOAN
        BK-0049|Paths Around the Pond|Pine Square|AVAILABLE
        BK-0050|Draw Your Neighborhood|Alder Hall|WITHDRAWN
        BK-0051|Letters from the Garden|Cedar Walk|ON_LOAN
        BK-0052|Notes on the Canal|Linden Market|AVAILABLE
        BK-0053|The Quiet Arcade|East Terrace|WITHDRAWN
        BK-0054|Clouds Over the Market|Elm House|ON_LOAN
        BK-0055|Night Reading|Canal Steps|AVAILABLE
        BK-0056|Stories from Willow Lane|Maple Court|WITHDRAWN
        BK-0057|Repairing Small Things|Willow Lane|ON_LOAN
        BK-0058|Hills Beyond the School|West Arcade|AVAILABLE
        BK-0059|A Year of Small Birds|River Gate|WITHDRAWN
        BK-0060|Tales From the Courtyard|Pine Square|ON_LOAN
        BK-0061|Map of Everyday Trees|Alder Hall|AVAILABLE
        BK-0062|The Ferry at Dawn|Cedar Walk|WITHDRAWN
        BK-0063|Kitchen Windows|Linden Market|ON_LOAN
        BK-0064|Paths Around the Pond|East Terrace|AVAILABLE
        BK-0065|Draw Your Neighborhood|Elm House|WITHDRAWN
        BK-0066|Letters from the Garden|Canal Steps|ON_LOAN
        BK-0067|Notes on the Canal|Maple Court|AVAILABLE
        BK-0068|The Quiet Arcade|Willow Lane|WITHDRAWN
        BK-0069|Clouds Over the Market|West Arcade|ON_LOAN
        BK-0070|Night Reading|River Gate|AVAILABLE
        BK-0071|Stories from Willow Lane|Pine Square|WITHDRAWN
        BK-0072|Repairing Small Things|Alder Hall|ON_LOAN
        BK-0073|Hills Beyond the School|Cedar Walk|AVAILABLE
        BK-0074|A Year of Small Birds|Linden Market|WITHDRAWN
        BK-0075|Tales From the Courtyard|East Terrace|ON_LOAN
        BK-0076|Map of Everyday Trees|Elm House|AVAILABLE
        BK-0077|The Ferry at Dawn|Canal Steps|WITHDRAWN
        BK-0078|Kitchen Windows|Maple Court|ON_LOAN
        BK-0079|Paths Around the Pond|Willow Lane|AVAILABLE
        BK-0080|Draw Your Neighborhood|West Arcade|WITHDRAWN
        BK-0081|Letters from the Garden|River Gate|ON_LOAN
        BK-0082|Notes on the Canal|Pine Square|AVAILABLE
        BK-0083|The Quiet Arcade|Alder Hall|WITHDRAWN
        BK-0084|Clouds Over the Market|Cedar Walk|ON_LOAN
        BK-0085|Night Reading|Linden Market|AVAILABLE
        BK-0086|Stories from Willow Lane|East Terrace|WITHDRAWN
        BK-0087|Repairing Small Things|Elm House|ON_LOAN
        BK-0088|Hills Beyond the School|Canal Steps|AVAILABLE
        BK-0089|A Year of Small Birds|Maple Court|WITHDRAWN
        BK-0090|Tales From the Courtyard|Willow Lane|ON_LOAN
        BK-0091|Map of Everyday Trees|West Arcade|AVAILABLE
        BK-0092|The Ferry at Dawn|River Gate|WITHDRAWN
        BK-0093|Kitchen Windows|Pine Square|ON_LOAN
        BK-0094|Paths Around the Pond|Alder Hall|AVAILABLE
        BK-0095|Draw Your Neighborhood|Cedar Walk|WITHDRAWN
        BK-0096|Letters from the Garden|Linden Market|ON_LOAN
        BK-0097|Notes on the Canal|East Terrace|AVAILABLE
        BK-0098|The Quiet Arcade|Elm House|WITHDRAWN
        BK-0099|Clouds Over the Market|Canal Steps|ON_LOAN
        BK-0100|Night Reading|Maple Court|AVAILABLE
        BK-0101|Stories from Willow Lane|Willow Lane|WITHDRAWN
        BK-0102|Repairing Small Things|West Arcade|ON_LOAN
        BK-0103|Hills Beyond the School|River Gate|AVAILABLE
        BK-0104|A Year of Small Birds|Pine Square|WITHDRAWN
        BK-0105|Tales From the Courtyard|Alder Hall|ON_LOAN
        BK-0106|Map of Everyday Trees|Cedar Walk|AVAILABLE
        BK-0107|The Ferry at Dawn|Linden Market|WITHDRAWN
        BK-0108|Kitchen Windows|East Terrace|ON_LOAN
        BK-0109|Paths Around the Pond|Elm House|AVAILABLE
        BK-0110|Draw Your Neighborhood|Canal Steps|WITHDRAWN
        BK-0111|Letters from the Garden|Maple Court|ON_LOAN
        BK-0112|Notes on the Canal|Willow Lane|AVAILABLE
        BK-0113|The Quiet Arcade|West Arcade|WITHDRAWN
        BK-0114|Clouds Over the Market|River Gate|ON_LOAN
        BK-0115|Night Reading|Pine Square|AVAILABLE
        BK-0116|Stories from Willow Lane|Alder Hall|WITHDRAWN
        BK-0117|Repairing Small Things|Cedar Walk|ON_LOAN
        BK-0118|Hills Beyond the School|Linden Market|AVAILABLE
        BK-0119|A Year of Small Birds|East Terrace|WITHDRAWN
        BK-0120|Tales From the Courtyard|Elm House|ON_LOAN
        BK-0121|Map of Everyday Trees|Canal Steps|AVAILABLE
        BK-0122|The Ferry at Dawn|Maple Court|WITHDRAWN
        BK-0123|Kitchen Windows|Willow Lane|ON_LOAN
        BK-0124|Paths Around the Pond|West Arcade|AVAILABLE
        BK-0125|Draw Your Neighborhood|River Gate|WITHDRAWN
        BK-0126|Letters from the Garden|Pine Square|ON_LOAN
        BK-0127|Notes on the Canal|Alder Hall|AVAILABLE
        BK-0128|The Quiet Arcade|Cedar Walk|WITHDRAWN
        BK-0129|Clouds Over the Market|Linden Market|ON_LOAN
        BK-0130|Night Reading|East Terrace|AVAILABLE
        BK-0131|Stories from Willow Lane|Elm House|WITHDRAWN
        BK-0132|Repairing Small Things|Canal Steps|ON_LOAN
        BK-0133|Hills Beyond the School|Maple Court|AVAILABLE
        BK-0134|A Year of Small Birds|Willow Lane|WITHDRAWN
        BK-0135|Tales From the Courtyard|West Arcade|ON_LOAN
        BK-0136|Map of Everyday Trees|River Gate|AVAILABLE
        BK-0137|The Ferry at Dawn|Pine Square|WITHDRAWN
        BK-0138|Kitchen Windows|Alder Hall|ON_LOAN
        BK-0139|Paths Around the Pond|Cedar Walk|AVAILABLE
        BK-0140|Draw Your Neighborhood|Linden Market|WITHDRAWN
        BK-0141|Letters from the Garden|East Terrace|ON_LOAN
        BK-0142|Notes on the Canal|Elm House|AVAILABLE
        BK-0143|The Quiet Arcade|Canal Steps|WITHDRAWN
        BK-0144|Clouds Over the Market|Maple Court|ON_LOAN
        BK-0145|Night Reading|Willow Lane|AVAILABLE
        """;

    private final Map<String, Copy> copies;

    private BookCatalog(Map<String, Copy> copies) {
        this.copies = Map.copyOf(copies);
    }

    public static BookCatalog openDemoCatalog() {
        Map<String, Copy> copies = new LinkedHashMap<>();
        for (String line : COPIES.lines().toList()) {
            String[] fields = line.split("\\|", -1);
            Copy copy = new Copy(fields[0], fields[1], fields[2], ShelfState.valueOf(fields[3]));
            if (copies.putIfAbsent(copy.number(), copy) != null) {
                throw new IllegalStateException("Duplicate copy number: " + copy.number());
            }
        }
        return new BookCatalog(copies);
    }

    public Optional<Copy> findCopy(String number) {
        return Optional.ofNullable(copies.get(number));
    }

    public Optional<String> browseReference(String kind, String code) {
        return switch (kind) {
            case "collection" -> CollectionGuide.describeCollection(code);
            case "shelf" -> ShelfLabels.findShelfLabel(code);
            case "subject" -> SubjectIndex.lookupSubject(code);
            default -> Optional.empty();
        };
    }
}
