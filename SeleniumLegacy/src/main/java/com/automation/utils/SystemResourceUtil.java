package com.automation.utils;

import oshi.SystemInfo;
import oshi.hardware.CentralProcessor;
import oshi.hardware.GlobalMemory;
import oshi.hardware.HardwareAbstractionLayer;

public class SystemResourceUtil {

    private static final SystemInfo systemInfo = new SystemInfo();
    private static final HardwareAbstractionLayer hardware = systemInfo.getHardware();
    private static long[] previousTicks = new long[CentralProcessor.TickType.values().length];

    /**
     * Get CPU usage as a percentage (between 0-100).
     * Call this method periodically; the first call initializes the baseline.
     */
    public static double getCpuUsagePercent() {
        CentralProcessor processor = hardware.getProcessor();
        double cpuLoad = processor.getSystemCpuLoadBetweenTicks(previousTicks) * 100;
        previousTicks = processor.getSystemCpuLoadTicks();
        return Math.round(cpuLoad * 100.0) / 100.0;
    }

    /**
     * Get total physical memory in MB.
     */
    public static long getTotalMemoryMB() {
        GlobalMemory memory = hardware.getMemory();
        return memory.getTotal() / (1024 * 1024);
    }

    /**
     * Get used physical memory in MB.
     */
    public static long getUsedMemoryMB() {
        GlobalMemory memory = hardware.getMemory();
        return (memory.getTotal() - memory.getAvailable()) / (1024 * 1024);
    }

    /**
     * Get available physical memory in MB.
     */
    public static long getAvailableMemoryMB() {
        GlobalMemory memory = hardware.getMemory();
        return memory.getAvailable() / (1024 * 1024);
    }

    /**
     * Get memory usage as a percentage.
     */
    public static double getMemoryUsagePercent() {
        GlobalMemory memory = hardware.getMemory();
        double usedPercent = ((double) (memory.getTotal() - memory.getAvailable()) / memory.getTotal()) * 100;
        return Math.round(usedPercent * 100.0) / 100.0;
    }

    /**
     * Get JVM heap memory used in MB.
     */
    public static long getJvmHeapUsedMB() {
        Runtime runtime = Runtime.getRuntime();
        return (runtime.totalMemory() - runtime.freeMemory()) / (1024 * 1024);
    }

    /**
     * Get JVM heap max memory in MB.
     */
    public static long getJvmHeapMaxMB() {
        return Runtime.getRuntime().maxMemory() / (1024 * 1024);
    }

    /**
     * Get a formatted snapshot of system resources.
     */
    public static String getResourceSnapshot() {
        StringBuilder sb = new StringBuilder();
        sb.append(String.format("CPU Usage: %.2f%%", getCpuUsagePercent()));
        sb.append(String.format(" | System Memory: %d MB used / %d MB total (%.2f%%)",
                getUsedMemoryMB(), getTotalMemoryMB(), getMemoryUsagePercent()));
        sb.append(String.format(" | JVM Heap: %d MB used / %d MB max",
                getJvmHeapUsedMB(), getJvmHeapMaxMB()));
        return sb.toString();
    }

    /**
     * Get detailed multi-line resource report.
     */
    public static String getDetailedResourceReport() {
        StringBuilder sb = new StringBuilder();
        sb.append("\n╔══════════════════════════════════════════════════════╗\n");
        sb.append("║           SYSTEM RESOURCE UTILIZATION                ║\n");
        sb.append("╠══════════════════════════════════════════════════════╣\n");
        sb.append(String.format("║  CPU Usage         : %.2f%%\n", getCpuUsagePercent()));
        sb.append(String.format("║  System Memory Used: %,d MB / %,d MB (%.2f%%)\n",
                getUsedMemoryMB(), getTotalMemoryMB(), getMemoryUsagePercent()));
        sb.append(String.format("║  Available Memory  : %,d MB\n", getAvailableMemoryMB()));
        sb.append(String.format("║  JVM Heap Used     : %,d MB / %,d MB\n",
                getJvmHeapUsedMB(), getJvmHeapMaxMB()));
        sb.append(String.format("║  Available Cores   : %d\n",
                hardware.getProcessor().getLogicalProcessorCount()));
        sb.append("╚══════════════════════════════════════════════════════╝");
        return sb.toString();
    }
}
