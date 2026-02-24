package com.automation.pages;

import com.microsoft.playwright.Page;
import com.microsoft.playwright.Locator;
import com.microsoft.playwright.options.AriaRole;

import java.util.List;

public class HomePage {

    private Page page;

    // Locators
    private String heading = "h1.heading";
    private String subHeading = "h2";
    private String availableLinks = "ul li a";

    public HomePage(Page page) {
        this.page = page;
    }

    public String getHeadingText() {
        return page.locator(heading).textContent();
    }

    public String getSubHeadingText() {
        return page.locator(subHeading).textContent();
    }

    public List<Locator> getAvailableLinks() {
        return page.locator(availableLinks).all();
    }

    public void clickLink(String linkText) {
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName(linkText).setExact(true)).click();
    }
}
