package com.automation.tests;

import com.automation.base.BaseTest;
import com.automation.pages.CheckboxPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class CheckboxTests extends BaseTest {

    private CheckboxPage checkboxPage;

    @BeforeMethod
    public void navigateToCheckboxPage() {
        navigateTo("/checkboxes");
        checkboxPage = new CheckboxPage(driver);
    }

    @Test(priority = 1, description = "Verify default state of checkboxes on page load")
    public void testCheckboxDefaultState() {
        Assert.assertEquals(checkboxPage.getCheckboxCount(), 2,
                "There should be exactly 2 checkboxes on the page");

        // Checkbox 1 is unchecked by default, Checkbox 2 is checked by default
        Assert.assertFalse(checkboxPage.isCheckboxChecked(0),
                "First checkbox should be unchecked by default");
        Assert.assertTrue(checkboxPage.isCheckboxChecked(1),
                "Second checkbox should be checked by default");
    }

    @Test(priority = 2, description = "Verify toggling checkboxes changes their state")
    public void testCheckboxToggle() {
        // Check the first checkbox
        checkboxPage.toggleCheckbox(0);
        Assert.assertTrue(checkboxPage.isCheckboxChecked(0),
                "First checkbox should be checked after clicking");

        // Uncheck the second checkbox
        checkboxPage.toggleCheckbox(1);
        Assert.assertFalse(checkboxPage.isCheckboxChecked(1),
                "Second checkbox should be unchecked after clicking");
    }
}
