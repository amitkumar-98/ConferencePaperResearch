package com.automation.tests;

import com.automation.base.BaseTest;
import com.automation.pages.AlertsPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class AlertsTests extends BaseTest {

    private AlertsPage alertsPage;

    @BeforeMethod
    public void navigateToAlertsPage() {
        navigateTo("/javascript_alerts");
        alertsPage = new AlertsPage(page);
    }

    @Test(priority = 1, description = "Verify handling a simple JS Alert")
    public void testJSAlert() {
        // In Playwright, dialog handler is registered before the click
        alertsPage.clickJSAlertAndAccept();

        Assert.assertEquals(alertsPage.getLastDialogMessage(), "I am a JS Alert",
                "Alert text should match expected message");

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You successfully clicked an alert",
                "Result should confirm alert was clicked");
    }

    @Test(priority = 2, description = "Verify accepting a JS Confirm dialog")
    public void testJSConfirmAccept() {
        alertsPage.clickJSConfirmAndAccept();

        Assert.assertEquals(alertsPage.getLastDialogMessage(), "I am a JS Confirm",
                "Confirm dialog text should match expected message");

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You clicked: Ok",
                "Result should show 'Ok' was clicked");
    }

    @Test(priority = 3, description = "Verify entering text in a JS Prompt dialog")
    public void testJSPrompt() {
        String testInput = "Hello Playwright!";
        alertsPage.clickJSPromptAndEnterText(testInput);

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You entered: " + testInput,
                "Result should display the entered text");
    }
}
