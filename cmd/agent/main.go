package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
)

type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type Request struct {
	Model    string    `json:"model"`
	Messages []Message `json:"messages"`
}

type Choice struct {
	Message Message `json:"message"`
}

type Response struct {
	Choices []Choice `json:"choices"`
}

func main() {
	fmt.Print(">")
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Scan()
	question := scanner.Text()
	message := Message{Role: "user", Content: question}
	request := Request{Model: "fake", Messages: []Message{message}}
	data, err := json.Marshal(request)
	if err != nil {
		fmt.Println("转换失败：", err)
		return
	}
	req, err := http.NewRequest("POST", "http://127.0.0.1:18080/v1/chat/completions", bytes.NewReader(data))
	if err != nil {
		fmt.Println("创建请求失败：", err)
		return
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer fake-key")

	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		fmt.Println("发送失败：", err)
		return
	}

	defer resp.Body.Close()
	fmt.Println(resp.Status)
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		fmt.Println("读取失败：", err)
		return
	}
	var response Response
	err = json.Unmarshal(body, &response)
	if err != nil {
		fmt.Println("解析失败：", err)
		return
	}
	fmt.Println(response.Choices[0].Message.Content)
}
