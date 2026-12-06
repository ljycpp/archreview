package sample;

import java.util.Collections;
import java.util.List;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        if (!request.knownRow()) return "EMPTY comparisons=0";

        List<Integer> seats = request.freeSeats();
        if (seats.isEmpty()) return "EMPTY comparisons=0";
        int comparisons = 0;
        int target = request.target();
        for (int left = 0; left < seats.size(); left++) {
            int best = left;
            for (int index = left + 1; index < seats.size(); index++) {
                comparisons++;
                if (preferred(seats.get(index), seats.get(best), target)) best = index;
            }
            Collections.swap(seats, left, best);
        }
        return "FOUND seat=" + seats.getFirst() + " comparisons=" + comparisons;
    }

    private static boolean preferred(int candidate, int current, int target) {
        int difference = Integer.compare(Math.abs(candidate - target), Math.abs(current - target));
        return difference < 0 || difference == 0 && candidate < current;
    }
}
