package report;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import loan.Loan;

public final class LoanReport {
    public record Result(List<LoanSummary> rows, long edgeVisits) {
        public Result {
            rows = List.copyOf(rows);
        }
    }

    public Result summarizeLoans(List<Loan> loans) {
        Set<String> readers = new LinkedHashSet<>();
        long edgeVisits = 0;
        for (Loan loan : loans) {
            edgeVisits++;
            readers.add(loan.readerId());
        }

        List<LoanSummary> rows = new ArrayList<>(readers.size());
        for (String reader : readers) {
            int count = 0;
            LocalDate mostRecent = LocalDate.MIN;
            for (Loan loan : loans) {
                edgeVisits++;
                if (reader.equals(loan.readerId())) {
                    count++;
                    if (loan.borrowedOn().isAfter(mostRecent)) {
                        mostRecent = loan.borrowedOn();
                    }
                }
            }
            rows.add(new LoanSummary(reader, count, mostRecent));
        }
        return new Result(rows, edgeVisits);
    }

    public Optional<String> readLayout(String code) {
        return ReportLayout.lookupReportLayout(code);
    }
}
