package loan;

import java.time.LocalDate;
import java.util.Objects;

public record Loan(String readerId, String copyNumber, LocalDate borrowedOn) {
    public Loan {
        Objects.requireNonNull(readerId, "readerId");
        Objects.requireNonNull(copyNumber, "copyNumber");
        Objects.requireNonNull(borrowedOn, "borrowedOn");
    }
}
