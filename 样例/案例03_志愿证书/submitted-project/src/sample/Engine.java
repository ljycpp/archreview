package sample;

final class Engine {
    @FunctionalInterface
    interface Signer {
        boolean trySign(String number);
    }

    static String execute(String[] args) {
        Request request = Request.parse(args);
        return new Engine().issue(request, new SimulatedSigner(request.mode()));
    }

    String issue(Request request, Signer signer) {
        if (request.existing()) return receipt("ISSUED", request, 0);
        boolean signed = signer.trySign(request.number());
        return receipt(signed ? "ISSUED" : "UNAVAILABLE", request, 1);
    }

    private String receipt(String state, Request request, int calls) {
        return state + " number=" + request.number() + " calls=" + calls;
    }

    private static final class SimulatedSigner implements Signer {
        private final String mode;
        private int calls;

        SimulatedSigner(String mode) {
            this.mode = mode;
        }

        @Override
        public boolean trySign(String number) {
            calls++;
            return mode.equals("normal") || mode.equals("temporary") && calls == 2;
        }
    }
}
