package sample;

import java.io.PrintStream;
import java.nio.charset.StandardCharsets;

public final class Main {
    private Main() {}

    public static int run(String[] args, PrintStream output, PrintStream diagnostics) {
        try {
            output.println(Engine.execute(args));
            return 0;
        } catch (IllegalArgumentException invalid) {
            diagnostics.println(invalid.getMessage());
            return 2;
        }
    }

    public static void main(String[] args) {
        var output = new PrintStream(System.out, true, StandardCharsets.UTF_8);
        var diagnostics = new PrintStream(System.err, true, StandardCharsets.UTF_8);
        System.exit(run(args, output, diagnostics));
    }
}
