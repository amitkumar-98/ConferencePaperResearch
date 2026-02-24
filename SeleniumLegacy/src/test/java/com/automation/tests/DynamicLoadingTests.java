package com.automation.tests;

import com.automation.base.BaseTest;
import com.automation.pages.DynamicLoadingPage;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class DynamicLoadingTests extends BaseTest {

    private DynamicLoadingPage dynamicLoadingPage;

    @BeforeMethod
    public void navigateToDynamicLoadingPage() {
        // Example 1: Element on page that is hidden
        navigateTo("/dynamic_loading/1");
        dynamicLoadingPage = new DynamicLoadingPage(driver);
    }

    @Test(priority = 1, description = "Verify dynamically loaded element appears after clicking Start")
    public void testDynamicLoading() {
        dynamicLoadingPage.clickStart();

        String finishText = dynamicLoadingPage.waitForFinishTextAndGet();
        Assert.assertEquals(finishText, "Hello World!",
                "Dynamically loaded text should be 'Hello World!'");
    }
}
