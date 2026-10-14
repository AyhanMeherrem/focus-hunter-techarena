public class Solution {
    /**
     * Simple example: scan right in steps of 10, stop once the sharpness falls
     * below half of the best value seen, then move back to the best position.
     * Main.runMotor(index) moves the motor and returns the sharpness there.
     * Return 0 on success, with the motor left at the chosen position.
     */
    public static int findPeak(int arrayLength) {
        int step = 10;
        int index = 0;
        int bestIndex = 0;
        int bestValue = Main.runMotor(0);

        while (index + step < arrayLength) {
            index += step;
            int value = Main.runMotor(index);
            if (value > bestValue) {
                bestIndex = index;
                bestValue = value;
            } else if (value < bestValue / 2) {
                break;
            }
        }
        Main.runMotor(bestIndex);
        return 0;
    }
}
