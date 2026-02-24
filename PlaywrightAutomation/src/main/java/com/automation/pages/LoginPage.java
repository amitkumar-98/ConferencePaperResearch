package com.automation.pages;

import com.microsoft.playwright.Page;

public class LoginPage {

    private Page page;

    // Locators
    private String usernameField = "#username";
    private String passwordField = "#password";
    private String loginButton = "button[type='submit']";
    private String flashMessage = "#flash";
    private String logoutButton = "a[href='/logout']";

    public LoginPage(Page page) {
        this.page = page;
    }

    public void enterUsername(String username) {
        page.locator(usernameField).fill(username);
    }

    public void enterPassword(String password) {
        page.locator(passwordField).fill(password);
    }

    public void clickLogin() {
        page.locator(loginButton).click();
    }

    public void login(String username, String password) {
        enterUsername(username);
        enterPassword(password);
        clickLogin();
    }

    public String getFlashMessage() {
        return page.locator(flashMessage).textContent().trim();
    }

    public boolean isLogoutButtonDisplayed() {
        return page.locator(logoutButton).isVisible();
    }
}
