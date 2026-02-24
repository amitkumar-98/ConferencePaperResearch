package com.automation.tests;

import com.automation.base.BaseTest;
import com.automation.pages.LoginPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class LoginTests extends BaseTest {

    private LoginPage loginPage;

    @BeforeMethod
    public void navigateToLoginPage() {
        navigateTo("/login");
        loginPage = new LoginPage(driver);
    }

    @Test(priority = 1, description = "Verify successful login with valid credentials")
    public void testSuccessfulLogin() {
        loginPage.login("tomsmith", "SuperSecretPassword!");

        String flashMessage = loginPage.getFlashMessage();
        Assert.assertTrue(flashMessage.contains("You logged into a secure area!"),
                "Success message should be displayed after valid login");
        Assert.assertTrue(loginPage.isLogoutButtonDisplayed(),
                "Logout button should be visible after successful login");
    }

    @Test(priority = 2, description = "Verify login failure with invalid credentials")
    public void testFailedLogin() {
        loginPage.login("invalidUser", "wrongPassword");

        String flashMessage = loginPage.getFlashMessage();
        Assert.assertTrue(flashMessage.contains("Your username is invalid!"),
                "Error message should be displayed for invalid credentials");
    }
}
