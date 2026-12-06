package sample;

import java.util.Locale;

final class LocaleMenu {
    static String resolve(String code) {
        return switch (code.toLowerCase(Locale.ROOT)) {
            case "zh", "en" -> code.toLowerCase(Locale.ROOT);
            default -> throw new IllegalArgumentException("语言须为 zh 或 en");
        };
    }
}
