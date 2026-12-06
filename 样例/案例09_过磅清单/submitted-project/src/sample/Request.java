package sample;

import java.util.ArrayList;
import java.util.List;

record Request(List<Parcel> parcels) {
    record Parcel(String id, int grams) {}

    static Request parse(String[] args) {
        if (args.length != 1) throw new IllegalArgumentException("需要过磅记录");
        String[] tokens = args[0].split(",", -1);
        if (tokens.length > 512) throw new IllegalArgumentException("最多 512 条过磅记录");
        var parcels = new ArrayList<Parcel>();
        for (var token : tokens) {
            String[] parts = token.split(":", -1);
            if (parts.length != 2 || !parts[0].matches("[A-Z0-9-]{1,16}")) {
                throw new IllegalArgumentException("包裹编号无效");
            }
            try {
                int weight = Integer.parseInt(parts[1]);
                if (weight < 0 || weight > 50000) throw new NumberFormatException();
                parcels.add(new Parcel(parts[0], weight));
            } catch (NumberFormatException malformed) {
                throw new IllegalArgumentException("重量须为 1 到 50000 克");
            }
        }
        return new Request(List.copyOf(parcels));
    }
}
