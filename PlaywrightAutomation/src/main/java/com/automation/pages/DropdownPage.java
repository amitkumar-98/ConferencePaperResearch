package com.automation.pages;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.options.SelectOption;

import java.util.List;

public class DropdownPage {

    private Page page;

    // Locators
    private String dropdownSelect = "#dropdown";
    private String pageHeading = "h3";

    public DropdownPage(Page page) {
        this.page = page;
    }

    public String getPageHeading() {
        return page.locator(pageHeading).textContent();
    }

    public void selectOptionByVisibleText(String text) {
        page.locator(dropdownSelect).selectOption(text);
    }

    public void selectOptionByValue(String value) {
        page.locator(dropdownSelect).selectOption(new SelectOption().setValue(value));
    }

    public String getSelectedOption() {
        return page.locator(dropdownSelect + " option:checked").textContent();
    }

    public List<String> getAllOptions() {
        return page.locator(dropdownSelect + " option").allTextContents();
    }
}
