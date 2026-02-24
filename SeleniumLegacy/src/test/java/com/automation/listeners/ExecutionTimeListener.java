package com.automation.listeners;

import com.automation.utils.SystemResourceUtil;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.testng.*;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * TestNG Listener that logs:
 * - Individual test method execution time
 * - Test class (file) level execution time
 * - Suite level execution time
 * - System resource utilization (CPU, Memory, JVM Heap)
 */
public class ExecutionTimeListener implements ISuiteListener, ITestListener, IClassListener {

    private static final Logger logger = LogManager.getLogger(ExecutionTimeListener.class);

    // Suite timing
    private long suiteStartTime;

    // Class-level timing: className -> startTime
    private final Map<String, Long> classStartTimeMap = new ConcurrentHashMap<>();

    // Per-test timing stored via ITestResult (TestNG handles this natively)

    // Track test counts
    private int totalPassed = 0;
    private int totalFailed = 0;
    private int totalSkipped = 0;

    // ========================
    //    SUITE LEVEL HOOKS
    // ========================

    @Override
    public void onStart(ISuite suite) {
        suiteStartTime = System.currentTimeMillis();
        logger.info("╔══════════════════════════════════════════════════════════════════╗");
        logger.info("║                    SUITE EXECUTION STARTED                      ║");
        logger.info("╠══════════════════════════════════════════════════════════════════╣");
        logger.info("║  Suite Name : {}", suite.getName());
        logger.info("║  Start Time : {}", new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS").format(new Date(suiteStartTime)));
        logger.info("╚══════════════════════════════════════════════════════════════════╝");

        // Log initial system resources
        logger.info("[RESOURCES AT SUITE START] {}", SystemResourceUtil.getResourceSnapshot());
    }

    @Override
    public void onFinish(ISuite suite) {
        long suiteEndTime = System.currentTimeMillis();
        long suiteDuration = suiteEndTime - suiteStartTime;

        logger.info("");
        logger.info("╔══════════════════════════════════════════════════════════════════╗");
        logger.info("║                    SUITE EXECUTION FINISHED                     ║");
        logger.info("╠══════════════════════════════════════════════════════════════════╣");
        logger.info("║  Suite Name      : {}", suite.getName());
        logger.info("║  Total Duration  : {}", formatDuration(suiteDuration));
        logger.info("║  Tests Passed    : {}", totalPassed);
        logger.info("║  Tests Failed    : {}", totalFailed);
        logger.info("║  Tests Skipped   : {}", totalSkipped);
        logger.info("║  Total Tests     : {}", (totalPassed + totalFailed + totalSkipped));
        logger.info("╠══════════════════════════════════════════════════════════════════╣");
        logger.info("║  End Time        : {}", new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS").format(new Date(suiteEndTime)));
        logger.info("╚══════════════════════════════════════════════════════════════════╝");

        // Log final system resources
        logger.info(SystemResourceUtil.getDetailedResourceReport());
    }

    // ========================
    //   CLASS (FILE) LEVEL HOOKS
    // ========================

    @Override
    public void onBeforeClass(ITestClass testClass) {
        String className = testClass.getRealClass().getSimpleName();
        classStartTimeMap.put(className, System.currentTimeMillis());

        logger.info("");
        logger.info("┌──────────────────────────────────────────────────────────────────┐");
        logger.info("│  TEST CLASS STARTED: {}", className);
        logger.info("│  Full Class: {}", testClass.getRealClass().getName());
        logger.info("└──────────────────────────────────────────────────────────────────┘");

        // Log resources at class start
        logger.info("[RESOURCES - {} START] {}", className, SystemResourceUtil.getResourceSnapshot());
    }

    @Override
    public void onAfterClass(ITestClass testClass) {
        String className = testClass.getRealClass().getSimpleName();
        Long startTime = classStartTimeMap.get(className);

        if (startTime != null) {
            long classDuration = System.currentTimeMillis() - startTime;
            logger.info("┌──────────────────────────────────────────────────────────────────┐");
            logger.info("│  TEST CLASS FINISHED: {}", className);
            logger.info("│  Class Execution Time: {}", formatDuration(classDuration));
            logger.info("└──────────────────────────────────────────────────────────────────┘");

            // Log resources at class end
            logger.info("[RESOURCES - {} END] {}", className, SystemResourceUtil.getResourceSnapshot());
        }
    }

    // ========================
    //   INDIVIDUAL TEST HOOKS
    // ========================

    @Override
    public void onTestStart(ITestResult result) {
        String testName = result.getMethod().getMethodName();
        String className = result.getTestClass().getRealClass().getSimpleName();

        logger.info("  ▶ STARTING TEST: {}.{}", className, testName);
        logger.info("    Description: {}", getDescription(result));
        logger.info("    [RESOURCES BEFORE TEST] {}", SystemResourceUtil.getResourceSnapshot());
    }

    @Override
    public void onTestSuccess(ITestResult result) {
        totalPassed++;
        logTestCompletion(result, "PASSED ✓");
    }

    @Override
    public void onTestFailure(ITestResult result) {
        totalFailed++;
        logTestCompletion(result, "FAILED ✗");
        logger.error("    Failure Reason: {}", result.getThrowable() != null ? result.getThrowable().getMessage() : "Unknown");
    }

    @Override
    public void onTestSkipped(ITestResult result) {
        totalSkipped++;
        logTestCompletion(result, "SKIPPED ⊘");
    }

    @Override
    public void onTestFailedButWithinSuccessPercentage(ITestResult result) {
        logTestCompletion(result, "FAILED (Within Success %)");
    }

    // ========================
    //   HELPER METHODS
    // ========================

    private void logTestCompletion(ITestResult result, String status) {
        String testName = result.getMethod().getMethodName();
        String className = result.getTestClass().getRealClass().getSimpleName();
        long durationMs = result.getEndMillis() - result.getStartMillis();

        logger.info("  ■ {} : {}.{}", status, className, testName);
        logger.info("    Test Execution Time: {}", formatDuration(durationMs));
        logger.info("    [RESOURCES AFTER TEST] {}", SystemResourceUtil.getResourceSnapshot());
        logger.info("  ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─");
    }

    private String getDescription(ITestResult result) {
        String desc = result.getMethod().getDescription();
        return (desc != null && !desc.isEmpty()) ? desc : "No description";
    }

    /**
     * Format duration from milliseconds to a human-readable string.
     * Examples: "1.234s", "1m 5.200s", "1h 2m 3.456s"
     */
    private String formatDuration(long millis) {
        if (millis < 1000) {
            return millis + "ms";
        }

        long hours = millis / 3_600_000;
        long minutes = (millis % 3_600_000) / 60_000;
        long seconds = (millis % 60_000) / 1000;
        long ms = millis % 1000;

        StringBuilder sb = new StringBuilder();
        if (hours > 0) sb.append(hours).append("h ");
        if (minutes > 0) sb.append(minutes).append("m ");
        sb.append(String.format("%d.%03ds", seconds, ms));

        return sb.toString().trim();
    }
}
