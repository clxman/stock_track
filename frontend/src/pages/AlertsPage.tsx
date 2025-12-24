import React, { useEffect, useState } from 'react';
import { Card, Table, Button, Space, Tag, Modal, Form, InputNumber, Select, Input, Switch, Popconfirm, message } from 'antd';
import { PlusOutlined, BellOutlined } from '@ant-design/icons';
import { useStockStore } from '../stores/stockStore';
import type { PriceAlert, AlertDirection } from '../types';
import dayjs from 'dayjs';

const AlertsPage: React.FC = () => {
  const { stocks, alerts, fetchStocks, fetchAlerts, addAlert, updateAlert, deleteAlert } = useStockStore();
  const [showForm, setShowForm] = useState(false);
  const [editingAlert, setEditingAlert] = useState<PriceAlert | null>(null);
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchStocks();
    fetchAlerts();
  }, [fetchStocks, fetchAlerts]);

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const data = {
        stock_id: values.stock_id,
        target_price: String(values.target_price),
        direction: values.direction,
        note: values.note || null,
        notify_email: values.notify_email ?? true,
        notify_wechat: values.notify_wechat ?? false,
      };

      if (editingAlert) {
        await updateAlert(editingAlert.id, data);
      } else {
        await addAlert(data);
      }

      message.success(editingAlert ? '更新成功' : '创建成功');
      setShowForm(false);
      setEditingAlert(null);
      form.resetFields();
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (alert: PriceAlert) => {
    setEditingAlert(alert);
    form.setFieldsValue({
      stock_id: alert.stock_id,
      target_price: parseFloat(alert.target_price),
      direction: alert.direction,
      note: alert.note,
      notify_email: alert.notify_email,
      notify_wechat: alert.notify_wechat,
    });
    setShowForm(true);
  };

  const handleToggleActive = async (alert: PriceAlert) => {
    await updateAlert(alert.id, { is_active: !alert.is_active });
    message.success(alert.is_active ? '已禁用' : '已启用');
  };

  const columns = [
    {
      title: '股票',
      dataIndex: 'stock',
      render: (_: unknown, record: PriceAlert) =>
        record.stock ? `${record.stock.name} (${record.stock.code})` : '-',
    },
    {
      title: '目标价格',
      dataIndex: 'target_price',
    },
    {
      title: '触发条件',
      dataIndex: 'direction',
      render: (direction: AlertDirection) => (
        <Tag color={direction === 'above' ? 'green' : 'red'}>
          {direction === 'above' ? '高于' : '低于'}
        </Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'is_triggered',
      render: (triggered: boolean, record: PriceAlert) => (
        <Space direction="vertical" size={0}>
          {triggered ? (
            <>
              <Tag color="orange">已触发</Tag>
              {record.triggered_at && (
                <span style={{ fontSize: '12px', color: '#999' }}>
                  {dayjs(record.triggered_at).format('YYYY-MM-DD HH:mm:ss')}
                </span>
              )}
            </>
          ) : record.is_active ? (
            <Tag color="green">监控中</Tag>
          ) : (
            <Tag>已禁用</Tag>
          )}
        </Space>
      ),
    },
    {
      title: '通知方式',
      render: (_: unknown, record: PriceAlert) => (
        <Space>
          {record.notify_email && <Tag>邮件</Tag>}
          {record.notify_wechat && <Tag>微信</Tag>}
        </Space>
      ),
    },
    {
      title: '备注',
      dataIndex: 'note',
      ellipsis: true,
    },
    {
      title: '操作',
      render: (_: unknown, record: PriceAlert) => (
        <Space>
          <a onClick={() => handleEdit(record)}>编辑</a>
          <a onClick={() => handleToggleActive(record)}>
            {record.is_active ? '禁用' : '启用'}
          </a>
          <Popconfirm title="确定删除?" onConfirm={() => deleteAlert(record.id)}>
            <a style={{ color: '#ff4d4f' }}>删除</a>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24, background: '#f0f2f5', minHeight: '100vh' }}>
      <Card
        title={
          <Space>
            <BellOutlined />
            价格监控
          </Space>
        }
        extra={
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingAlert(null);
              form.resetFields();
              setShowForm(true);
            }}
          >
            添加监控
          </Button>
        }
      >
        <Table
          dataSource={alerts}
          columns={columns}
          rowKey="id"
          pagination={false}
        />
      </Card>

      <Modal
        title={editingAlert ? '编辑监控' : '添加监控'}
        open={showForm}
        onCancel={() => {
          setShowForm(false);
          setEditingAlert(null);
          form.resetFields();
        }}
        onOk={handleSubmit}
        confirmLoading={loading}
      >
        <Form form={form} layout="vertical" initialValues={{ notify_email: true, notify_wechat: false }}>
          <Form.Item name="stock_id" label="股票" rules={[{ required: true }]}>
            <Select placeholder="选择股票">
              {stocks.map((s) => (
                <Select.Option key={s.id} value={s.id}>
                  {s.name} ({s.code})
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item name="target_price" label="目标价格" rules={[{ required: true }]}>
            <InputNumber style={{ width: '100%' }} precision={2} min={0} />
          </Form.Item>

          <Form.Item name="direction" label="触发条件" rules={[{ required: true }]}>
            <Select>
              <Select.Option value="above">高于目标价</Select.Option>
              <Select.Option value="below">低于目标价</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item name="note" label="备注">
            <Input.TextArea rows={2} />
          </Form.Item>

          <Form.Item name="notify_email" label="邮件通知" valuePropName="checked">
            <Switch />
          </Form.Item>

          <Form.Item name="notify_wechat" label="微信通知" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default AlertsPage;
