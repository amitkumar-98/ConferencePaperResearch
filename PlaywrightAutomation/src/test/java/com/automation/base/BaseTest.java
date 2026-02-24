package com.automation.base;

import com.automation.utils.ConfigReader;
import com.microsoft.playwright.Browser;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.BrowserType;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Playwright;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.BeforeMethod;

public class BaseTest {

    protected Playwright playwright;
    protected Browser browser;
    protected BrowserContext context;
    protected Page page;

    @BeforeMethod
    public void setUp() {
        playwright = Playwright.create();

        String browserName = ConfigReader.getBrowser().toLowerCase();
        BrowserType.LaunchOptions launchOptions = new BrowserType.LaunchOptions()
                .setHeadless(false);

        switch (browserName) {
            case "chrome":
            case "chromium":
                browser = playwright.chromium().launch(launchOptions);
                break;
            case "firefox":
                browser = playwright.firefox().launch(launchOptions);
                break;
            case "edge":
            case "msedge":
                browser = playwright.chromium().launch(launchOptions.setChannel("msedge"));
                break;
            default:
                throw new RuntimeException("Browser '" + browserName + "' is not supported.");
        }

        Browser.NewContextOptions contextOptions = new Browser.NewContextOptions()
                .setViewportSize(1920, 1080);
        context = browser.newContext(contextOptions);

        // Set default timeout (equivalent to implicit wait)
        page = context.newPage();
        page.setDefaultTimeout(ConfigReader.getImplicitWait() * 1000);
        page.setDefaultNavigationTimeout(ConfigReader.getPageLoadTimeout() * 1000);
    }

    @AfterMethod
    public void tearDown() {
        if (page != null) {
            page.close();
        }
        if (context != null) {
            context.close();
        }
        if (browser != null) {
            browser.close();
        }
        if (playwright != null) {
            playwright.close();
        }
    }

    protected void navigateTo(String path) {
        page.navigate(ConfigReader.getBaseUrl() + path);
    }
}
