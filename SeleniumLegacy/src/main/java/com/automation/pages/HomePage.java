package com.automation.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

import java.util.List;

public class HomePage {

    private WebDriver driver;

    // Locators
    private By heading = By.cssSelector("h1.heading");
    private By subHeading = By.cssSelector("h2");
    private By availableLinks = By.cssSelector("ul li a");

    public HomePage(WebDriver driver) {
        this.driver = driver;
    }

    public String getHeadingText() {
        return driver.findElement(heading).getText();
    }

    public String getSubHeadingText() {
        return driver.findElement(subHeading).getText();
    }

    public List<WebElement> getAvailableLinks() {
        return driver.findElements(availableLinks);
    }

    public void clickLink(String linkText) {
        driver.findElement(By.linkText(linkText)).click();
    }
}
