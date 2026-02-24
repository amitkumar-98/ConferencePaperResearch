package com.automation.pages;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.Locator;

import java.util.List;

public class CheckboxPage {

    private Page page;

    // Locators
    private String checkboxes = "#checkboxes input[type='checkbox']";
    private String pageHeading = "h3";

    public CheckboxPage(Page page) {
        this.page = page;
    }

    public String getPageHeading() {
        return page.locator(pageHeading).textContent();
    }

    public List<Locator> getAllCheckboxes() {
        return page.locator(checkboxes).all();
    }

    public boolean isCheckboxChecked(int index) {
        return getAllCheckboxes().get(index).isChecked();
    }

    public void toggleCheckbox(int index) {
        getAllCheckboxes().get(index).click();
    }

    public int getCheckboxCount() {
        return getAllCheckboxes().size();
    }
}
