package report;

import java.time.LocalDate;

public record LoanSummary(String readerId, int loanCount, LocalDate mostRecent) {
    public String printRow() {
        return readerId + " " + loanCount + " " + mostRecent;
    }
}
