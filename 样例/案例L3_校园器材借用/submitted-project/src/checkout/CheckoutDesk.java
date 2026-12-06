package checkout;

import access.EligibilityPolicy;
import access.EligibilityPolicy.Group;
import checkout.CheckoutResult.Status;
import equipment.Asset;
import equipment.AssetRegistry;
import java.util.HashSet;
import java.util.Optional;
import java.util.Set;

public final class CheckoutDesk {
    private final Set<String> checkedOut = new HashSet<>();

    public CheckoutResult registerCheckout(String code, Group group, int days) {
        Optional<Asset> match = AssetRegistry.locateAsset(code);
        if (match.isEmpty()) {
            return new CheckoutResult(Status.UNKNOWN_ASSET, code, days);
        }
        Asset asset = match.get();
        if (asset.condition() == Asset.Condition.MAINTENANCE) {
            return new CheckoutResult(Status.IN_MAINTENANCE, code, days);
        }
        if (!EligibilityPolicy.permitsGroup(group, asset)) {
            return new CheckoutResult(Status.STAFF_ONLY, code, days);
        }
        if (days < 1 || days > asset.maxDays()) {
            return new CheckoutResult(Status.INVALID_TERM, code, days);
        }
        Status status = checkedOut.add(code) ? Status.CHECKED_OUT : Status.ALREADY_CHECKED_OUT;
        return new CheckoutResult(status, code, days);
    }

    public static Optional<String> lookupCheckoutReference(String kind, String code) {
        return switch (kind) {
            case "rules" -> LoanRules.readLoanGuide(code);
            case "return" -> ReturnStations.findReturnStation(code);
            default -> Optional.empty();
        };
    }
}
