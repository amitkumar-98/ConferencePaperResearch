package com.automation.tests;

import com.automation.base.BaseTest;
import com.automation.pages.DropdownPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

import java.util.List;

public class DropdownTests extends BaseTest {

    private DropdownPage dropdownPage;

    @BeforeMethod
    public void navigateToDropdownPage() {
        navigateTo("/dropdown");
        dropdownPage = new DropdownPage(driver);
    }

    @Test(priority = 1, description = "Verify default selected option in dropdown")
    public void testDropdownDefaultOption() {
        String selectedOption = dropdownPage.getSelectedOption();
        Assert.assertEquals(selectedOption, "Please select an option",
                "Default option should be 'Please select an option'");
    }

    @Test(priority = 2, description = "Verify selecting options from dropdown by visible text")
    public void testDropdownSelection() {
        // Select Option 1
        dropdownPage.selectOptionByVisibleText("Option 1");
        Assert.assertEquals(dropdownPage.getSelectedOption(), "Option 1",
                "Selected option should be 'Option 1'");

        // Select Option 2
        dropdownPage.selectOptionByVisibleText("Option 2");
        Assert.assertEquals(dropdownPage.getSelectedOption(), "Option 2",
                "Selected option should be 'Option 2'");
    }
}
