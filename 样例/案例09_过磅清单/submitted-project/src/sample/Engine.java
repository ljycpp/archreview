package sample;

import java.util.ArrayList;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        var seen = new ArrayList<String>();
        int probes = 0;
        long total = 0;
        for (var parcel : request.parcels()) {
            boolean duplicate = false;
            for (String id : seen) {
                probes++;
                if (id.equals(parcel.id())) {
                    duplicate = true;
                    break;
                }
            }
            if (duplicate) continue;
            seen.add(parcel.id());
            total += parcel.grams();
        }
        return "TOTAL packages=" + seen.size() + " grams=" + total + " probes=" + probes;
    }
}
