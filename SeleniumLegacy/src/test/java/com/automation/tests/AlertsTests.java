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
        alertsPage = new AlertsPage(driver);
    }

    @Test(priority = 1, description = "Verify handling a simple JS Alert")
    public void testJSAlert() {
        alertsPage.clickJSAlertButton();

        String alertText = alertsPage.getAlertText();
        Assert.assertEquals(alertText, "I am a JS Alert",
                "Alert text should match expected message");

        alertsPage.acceptAlert();

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You successfully clicked an alert",
                "Result should confirm alert was clicked");
    }

    @Test(priority = 2, description = "Verify accepting a JS Confirm dialog")
    public void testJSConfirmAccept() {
        alertsPage.clickJSConfirmButton();

        String alertText = alertsPage.getAlertText();
        Assert.assertEquals(alertText, "I am a JS Confirm",
                "Confirm dialog text should match expected message");

        alertsPage.acceptAlert();

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You clicked: Ok",
                "Result should show 'Ok' was clicked");
    }

    @Test(priority = 3, description = "Verify entering text in a JS Prompt dialog")
    public void testJSPrompt() {
        alertsPage.clickJSPromptButton();

        String testInput = "Hello Selenium!";
        alertsPage.sendTextToAlert(testInput);

        String resultText = alertsPage.getResultText();
        Assert.assertEquals(resultText, "You entered: " + testInput,
                "Result should display the entered text");
    }
}
