import requests
import json

url = "https://openapi-rdc.aliyuncs.com/oapi/v1/projex/organizations/62cf7f0b487c500c27f70f94/workitems"

payload = json.dumps({
    # 负责人（assignedTo）：云效用户的唯一标识，必须是系统中存在的有效用户ID
    "assignedTo": "62f36e2d90b1cc63542c5b2e",

    # 自定义字段集合（customFieldValues）：key为字段的identifier，value为字段的值
    # 注意：对于单选/多选字段，value通常使用选项的identifier，而非显示文本
    "customFieldValues": {
        # 优先级（priority）：使用选项的identifier，此处 "09dbb8bf7ee54cba5f2523d1ff" 对应 "低"
        "priority": "09dbb8bf7ee54cba5f2523d1ff",#从帮我吧传递值（对照规则："displayValue": "紧急","identifier": "c974669ad0c3f11d202eebc8a1","displayValue": "高","identifier": "75564082f85c23da87dd1d4783" "displayValue": "中","identifier": "3a8da1c652c6c84f838c2fb838" "displayValue": "低","identifier": "09dbb8bf7ee54cba5f2523d1ff"）
        # 严重程度（seriousLevel）：使用选项的identifier，"3ece6291aeeb739c3402b99fbe" 对应 "4-轻微"
        "seriousLevel": "3ece6291aeeb739c3402b99fbe",##从帮我吧传递值（对照规则"displayValue": "1-致命","identifier": "cbce7c1db658b880029aedca9a","displayValue": "2-严重","identifier": "e6b5e75b4aa69ce1a105063e33"，"displayValue": "3-一般","identifier": "171b5b3020ee6f03e287b64767","displayValue": "4-轻微","identifier": "3ece6291aeeb739c3402b99fbe",）
        # 缺陷环境（自定义字段）：直接使用显示值（该字段的选项值为 "线上环境"不变）
        "7e6cd145b1edbec004adbae072": "线上环境",#固定值不变
        # 缺陷类型（自定义字段）：直接使用显示值
        "4d648eddab44f0076c80b1702e": "功能问题",#对照缺陷类型
        # 业务域（自定义字段）：直接使用显示值
        "a94d7092ee53ccce25fd4cfd30": "RPA-核心引擎",#对照业务域
        # 发现版本（自定义字段）：直接使用显示值
        "c40f474ad6abfa8022e2a5b0d1": "7.3.5",#对照发现版本
        # 问题来源（自定义字段）：直接使用显示值
        "76b8870aefe54984080cb85ed3": "内部反馈",#固定值不变
        # 关联服务端（自定  义字段）：直接使用显示值
        "b02f4077cea90eab1a18b74194": "不涉及",#固定值不变
        # 客户名称（自定义字段）：文本输入，直接填写客户全称
        "5acdc85ec65b3b695b2d70cb1e": "XX科技有限公司",
        # 故障（BUG）原因（自定义字段）：文本输入，描述问题根因
        # "daec5cdcfa9f708b39a8d8c004": "接口超时导致数据同步失败"#故障原因暂时不上传
    },

    # 工作项描述（description）：支持纯文本或富文本，具体格式由 formatType 决定
    "description": "描述test",#"descript"字段
    # 描述格式（formatType）：RICHTEXT 表示富文本格式，PLAINTEXT 表示纯文本
    "formatType": "RICHTEXT",
    # 操作人ID（operatorId）：执行此次创建操作的用户ID，通常与负责人相同
    "operatorId": "62f36e2d90b1cc63542c5b2e",#不变
    # 项目ID（spaceId）：工作项所属项目的唯一标识
    "spaceId": "c2ffb258fe7387e0c373fb4e02",#不变
    # 工作项标题（subject）：简短描述工作项内容
    "subject": "标题test",#"subject"字段
    # 验证者（verifier）：云效用户ID，指定验证该工作项的人员（通常用于缺陷）
    "verifier": "62f36e2d90b1cc63542c5b2e",#不变
    # 工作项类型ID（workitemTypeId）：指定创建的工作项类型（如需求、缺陷、任务等）
    "workitemTypeId": "37da3a07df4d08aef2e3b393"#不变
})

headers = {
    # 云效认证 Token（x-yunxiao-token）：通过云效控制台获取的临时或长期访问令牌
    'x-yunxiao-token': 'pt-AGjNqNjZAMW3Xa6hGDunJhmq_065b5172-a995-4ce9-b3fc-0c1aa34383cb',
    # 内容类型（Content-Type）：告知服务端请求体为 JSON 格式
    'Content-Type': 'application/json'
}

# 发送 POST 请求，url 为云效开放 API 地址
response = requests.request("POST", url, headers=headers, data=payload)

# 打印响应内容，可查看创建结果或错误信息
print(response.text)