package com.automation.pages;

import com.microsoft.playwright.Page;

public class DynamicLoadingPage {

    private Page page;

    // Locators
    private String startButton = "#start button";
    private String loadingIndicator = "#loading";
    private String finishText = "#finish h4";

    public DynamicLoadingPage(Page page) {
        this.page = page;
    }

    public void clickStart() {
        page.locator(startButton).click();
    }

    public boolean isLoadingDisplayed() {
        return page.locator(loadingIndicator).isVisible();
    }

    public String waitForFinishTextAndGet() {
        page.locator(finishText).waitFor(new com.microsoft.playwright.Locator.WaitForOptions().setTimeout(15000));
        return page.locator(finishText).textContent();
    }
}
