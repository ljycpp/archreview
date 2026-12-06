package access;

import equipment.Asset;
import java.util.Optional;

public final class EligibilityPolicy {
    public enum Group {
        CLASS, CLUB, STAFF
    }

    private EligibilityPolicy() {
    }

    public static Optional<Group> readBorrowerGroup(String text) {
        return switch (text) {
            case "class" -> Optional.of(Group.CLASS);
            case "club" -> Optional.of(Group.CLUB);
            case "staff" -> Optional.of(Group.STAFF);
            default -> Optional.empty();
        };
    }

    public static boolean permitsGroup(Group group, Asset asset) {
        return asset.access() == Asset.Access.GENERAL || group == Group.STAFF;
    }

    public static Optional<String> lookupAccessReference(String kind, String code) {
        return switch (kind) {
            case "campus" -> CampusDirectory.findServiceDesk(code);
            case "program" -> ProgramGuide.findProgramGuidance(code);
            default -> Optional.empty();
        };
    }
}
