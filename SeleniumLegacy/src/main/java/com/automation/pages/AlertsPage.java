package com.automation.pages;

import org.openqa.selenium.Alert;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class AlertsPage {

    private WebDriver driver;

    // Locators
    private By jsAlertButton = By.cssSelector("button[onclick='jsAlert()']");
    private By jsConfirmButton = By.cssSelector("button[onclick='jsConfirm()']");
    private By jsPromptButton = By.cssSelector("button[onclick='jsPrompt()']");
    private By resultText = By.id("result");

    public AlertsPage(WebDriver driver) {
        this.driver = driver;
    }

    public void clickJSAlertButton() {
        driver.findElement(jsAlertButton).click();
    }

    public void clickJSConfirmButton() {
        driver.findElement(jsConfirmButton).click();
    }

    public void clickJSPromptButton() {
        driver.findElement(jsPromptButton).click();
    }

    public String getAlertText() {
        Alert alert = driver.switchTo().alert();
        return alert.getText();
    }

    public void acceptAlert() {
        driver.switchTo().alert().accept();
    }

    public void dismissAlert() {
        driver.switchTo().alert().dismiss();
    }

    public void sendTextToAlert(String text) {
        Alert alert = driver.switchTo().alert();
        alert.sendKeys(text);
        alert.accept();
    }

    public String getResultText() {
        return driver.findElement(resultText).getText();
    }
}
