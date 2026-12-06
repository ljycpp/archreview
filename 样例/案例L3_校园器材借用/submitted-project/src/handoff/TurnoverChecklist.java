package handoff;

import java.util.List;
import java.util.Optional;

public final class TurnoverChecklist {
    private TurnoverChecklist() {
    }

    public static Optional<List<String>> prepareHandoff(String kit, String handling) {
        return KitInventory.findPackingList(kit)
                .flatMap(packing -> SafetyGuide.findHandlingNote(handling)
                        .map(note -> List.of("Packing: " + packing, "Handling: " + note)));
    }
}
