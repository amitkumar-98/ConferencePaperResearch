package com.automation.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;

import java.util.List;

public class CheckboxPage {

    private WebDriver driver;

    // Locators
    private By checkboxes = By.cssSelector("#checkboxes input[type='checkbox']");
    private By pageHeading = By.tagName("h3");

    public CheckboxPage(WebDriver driver) {
        this.driver = driver;
    }

    public String getPageHeading() {
        return driver.findElement(pageHeading).getText();
    }

    public List<WebElement> getAllCheckboxes() {
        return driver.findElements(checkboxes);
    }

    public boolean isCheckboxChecked(int index) {
        return getAllCheckboxes().get(index).isSelected();
    }

    public void toggleCheckbox(int index) {
        getAllCheckboxes().get(index).click();
    }

    public int getCheckboxCount() {
        return getAllCheckboxes().size();
    }
}
