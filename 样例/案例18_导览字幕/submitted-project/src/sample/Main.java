package sample;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length != 2) {
                throw new IllegalArgumentException("用法：语言 点位");
            }
            String locale = LocaleMenu.resolve(args[0]);
            System.out.println(new Guide(CaptionBook.demo()).caption(locale, args[1]));
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
