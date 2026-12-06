package notice;

import java.util.Optional;

public final class NoticeGateway {
    private final boolean noticeUnavailable;
    private Optional<String> outboxEntry = Optional.empty();

    public NoticeGateway(boolean noticeUnavailable) {
        this.noticeUnavailable = noticeUnavailable;
    }

    public boolean sendDecision(String requestId, String decision) {
        if (noticeUnavailable) {
            return false;
        }
        outboxEntry = Optional.of(requestId + " " + decision);
        return true;
    }

    public Optional<String> outboxEntry() {
        return outboxEntry;
    }

    public static Optional<String> previewDispatch(String messageCode, String routeCode) {
        return NoticeTemplate.lookupTemplate(messageCode)
                .flatMap(text -> RoutingDirectory.lookupHandoffRoute(routeCode)
                        .map(route -> text + System.lineSeparator() + route));
    }
}
