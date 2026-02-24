package com.automation.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.Select;

import java.util.List;
import java.util.stream.Collectors;

public class DropdownPage {

    private WebDriver driver;

    // Locators
    private By dropdownSelect = By.id("dropdown");
    private By pageHeading = By.tagName("h3");

    public DropdownPage(WebDriver driver) {
        this.driver = driver;
    }

    public String getPageHeading() {
        return driver.findElement(pageHeading).getText();
    }

    public void selectOptionByVisibleText(String text) {
        Select select = new Select(driver.findElement(dropdownSelect));
        select.selectByVisibleText(text);
    }

    public void selectOptionByValue(String value) {
        Select select = new Select(driver.findElement(dropdownSelect));
        select.selectByValue(value);
    }

    public String getSelectedOption() {
        Select select = new Select(driver.findElement(dropdownSelect));
        return select.getFirstSelectedOption().getText();
    }

    public List<String> getAllOptions() {
        Select select = new Select(driver.findElement(dropdownSelect));
        return select.getOptions().stream()
                .map(WebElement::getText)
                .collect(Collectors.toList());
    }
}
