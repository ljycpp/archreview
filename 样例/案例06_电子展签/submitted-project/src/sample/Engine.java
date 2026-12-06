package sample;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.StringJoiner;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        String digest = digest(request.raw());
        String preview = render(request);
        String cachedPreview = readCache(request.cache(), digest);
        int rendered = request.names().size();
        if (cachedPreview != null) return report("REUSED", rendered, digest, cachedPreview);
        return report("BUILT", rendered, digest, preview);
    }

    private static String render(Request request) {
        var labels = new StringJoiner("/");
        for (String name : request.names()) labels.add("[" + name + "]");
        return labels.toString();
    }

    private static String readCache(String raw, String digest) {
        if (raw.equals("-")) return null;
        String[] parts = raw.split(":", 2);
        if (parts.length != 2 || !parts[0].matches("[a-f0-9]{64}")
                || !parts[1].matches("(\\[[\\p{L}\\p{N}-]{1,30}\\]/)*\\[[\\p{L}\\p{N}-]{1,30}\\]")) {
            throw new IllegalArgumentException("缓存凭据格式无效");
        }
        return parts[0].equals(digest) ? parts[1] : null;
    }

    private static String report(String state, int rendered, String digest, String labels) {
        return state + " rendered=" + rendered + "\ncache=" + digest + ":" + labels;
    }

    private static String digest(String raw) {
        try {
            byte[] bytes = MessageDigest.getInstance("SHA-256").digest(raw.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(bytes);
        } catch (NoSuchAlgorithmException failure) {
            throw new IllegalStateException("SHA-256 unavailable", failure);
        }
    }
}
