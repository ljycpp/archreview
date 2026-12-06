package sample;

import java.util.List;

final class SealSummary {
    record Summary(int digital, int paper, int recordReads) {}
    private record Count(int matches, int reads) {}

    Summary count(List<SealBook.Entry> records) {
        Count digital = countKind(records, SealBook.Kind.DIGITAL);
        Count paper = countKind(records, SealBook.Kind.PAPER);
        return new Summary(digital.matches(), paper.matches(), digital.reads() + paper.reads());
    }

    private Count countKind(List<SealBook.Entry> records, SealBook.Kind kind) {
        int matches = 0;
        int reads = 0;
        for (var entry : records) {
            reads++;
            if (entry.kind() == kind) {
                matches++;
            }
        }
        return new Count(matches, reads);
    }
}
