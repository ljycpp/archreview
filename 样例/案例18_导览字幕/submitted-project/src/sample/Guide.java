package sample;

final class Guide {
    private final CaptionBook book;

    Guide(CaptionBook book) {
        this.book = book;
    }

    String caption(String locale, String point) {
        if (!book.points().contains(point)) {
            throw new IllegalArgumentException("点位须为 gate 或 garden");
        }
        String text = book.text(locale, point);
        if (text != null) {
            return text;
        }
        return book.text("zh", point);
    }
}
