package sample;

import java.util.Map;
import java.util.Set;

record CaptionBook(Map<String, Map<String, String>> translated, Set<String> points) {
    static CaptionBook demo() {
        return new CaptionBook(Map.of("zh", Map.of("gate", "入口", "garden", "药用花园"),
                "en", Map.of("gate", "Entrance")), Set.of("gate", "garden"));
    }

    String text(String locale, String point) {
        return translated.get(locale).get(point);
    }
}
