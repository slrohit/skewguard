final class Discount {
    static int apply(int cents, int percent) {
        return cents - (cents * percent / 100);
    }
}
