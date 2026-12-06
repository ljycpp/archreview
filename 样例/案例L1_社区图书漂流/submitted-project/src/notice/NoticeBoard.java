package notice;

import java.util.Optional;

public final class NoticeBoard {
    private NoticeBoard() {
    }

    public static Optional<String> previewNotice(String textCode, String channelCode) {
        return NoticeTemplate.lookupNoticeWording(textCode)
                .flatMap(text -> DeliveryChannel.lookupDeliveryMethod(channelCode)
                        .map(channel -> text + System.lineSeparator() + channel));
    }
}
